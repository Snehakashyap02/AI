"""
Spaced Repetition System (SRS) Routes for AI LifeOS
"""
from flask import Blueprint, render_template, request, redirect, url_for, jsonify, flash
from flask_login import login_required, current_user
from app import db
from app.models.srs import SRSCard, SRSReviewLog
from datetime import datetime, timedelta
import json

srs_bp = Blueprint('srs', __name__, url_prefix='/srs')


@srs_bp.route('/')
@login_required
def index():
    """SRS Dashboard"""
    # Get all cards
    cards = SRSCard.query.filter_by(user_id=current_user.id).all()
    
    # Get due cards
    due_cards = SRSCard.query.filter(
        SRSCard.user_id == current_user.id,
        SRSCard.next_review <= datetime.utcnow()
    ).order_by(SRSCard.next_review).all()
    
    # Get statistics
    total_cards = len(cards)
    new_cards = len([c for c in cards if c.status == "New"])
    learning_cards = len([c for c in cards if c.status == "Learning"])
    mature_cards = len([c for c in cards if c.status == "Mature"])
    due_count = len(due_cards)
    
    # Calculate average success rate
    avg_success = sum([c.success_rate for c in cards if c.total_reviews > 0]) / len([c for c in cards if c.total_reviews > 0]) if any(c.total_reviews > 0 for c in cards) else 0
    
    # Get recent activity (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_reviews = SRSReviewLog.query.filter(
        SRSReviewLog.user_id == current_user.id,
        SRSReviewLog.reviewed_at >= week_ago
    ).all()
    
    daily_stats = {}
    for review in recent_reviews:
        date_key = review.reviewed_at.date().isoformat()
        if date_key not in daily_stats:
            daily_stats[date_key] = {'total': 0, 'correct': 0}
        daily_stats[date_key]['total'] += 1
        if review.quality >= 3:
            daily_stats[date_key]['correct'] += 1
    
    return render_template('srs/dashboard.html',
                           cards=cards,
                           due_cards=due_cards,
                           total_cards=total_cards,
                           new_cards=new_cards,
                           learning_cards=learning_cards,
                           mature_cards=mature_cards,
                           due_count=due_count,
                           avg_success=round(avg_success, 1),
                           daily_stats=json.dumps(daily_stats))


@srs_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_card():
    """Create new SRS card"""
    if request.method == 'POST':
        front = request.form.get('front')
        back = request.form.get('back')
        category = request.form.get('category', '')
        tags = request.form.get('tags', '')
        
        if not front or not back:
            flash('Please provide both front and back of the card', 'danger')
            return redirect(url_for('srs.create_card'))
        
        card = SRSCard(
            user_id=current_user.id,
            front=front,
            back=back,
            category=category,
            tags=tags
        )
        db.session.add(card)
        db.session.commit()
        
        flash('Card created successfully!', 'success')
        return redirect(url_for('srs.index'))
    
    return render_template('srs/create.html')


@srs_bp.route('/bulk-create', methods=['GET', 'POST'])
@login_required
def bulk_create():
    """Bulk create cards from text"""
    if request.method == 'POST':
        text = request.form.get('cards_text', '')
        category = request.form.get('category', '')
        
        # Parse cards - format: front || back (one per line)
        lines = text.strip().split('\n')
        created = 0
        
        for line in lines:
            if '||' in line:
                parts = line.split('||', 1)
                front = parts[0].strip()
                back = parts[1].strip()
                
                if front and back:
                    card = SRSCard(
                        user_id=current_user.id,
                        front=front,
                        back=back,
                        category=category
                    )
                    db.session.add(card)
                    created += 1
        
        if created > 0:
            db.session.commit()
            flash(f'Successfully created {created} cards!', 'success')
        else:
            flash('No valid cards found. Use format: front || back', 'warning')
        
        return redirect(url_for('srs.index'))
    
    return render_template('srs/bulk_create.html')


def card_to_dict(card):
    """Convert SRSCard object to dictionary for JSON serialization"""
    return {
        'id': card.id,
        'front': card.front,
        'back': card.back,
        'category': card.category,
        'tags': card.tags,
        'status': card.status,
        'interval': card.interval,
        'ease_factor': card.ease_factor,
        'next_review': card.next_review.isoformat() if card.next_review else None,
        'total_reviews': card.total_reviews,
        'success_rate': card.success_rate
    }

@srs_bp.route('/study')
@login_required
def study():
    """Study due cards"""
    # Get due cards
    due_cards = SRSCard.query.filter(
        SRSCard.user_id == current_user.id,
        SRSCard.next_review <= datetime.utcnow()
    ).order_by(SRSCard.next_review).limit(20).all()
    
    if not due_cards:
        flash('No cards due for review! Great job!', 'info')
        return redirect(url_for('srs.index'))
    
    # Convert to dictionaries for JSON serialization
    cards_data = [card_to_dict(card) for card in due_cards]
    
    return render_template('srs/study.html', cards=due_cards, cards_json=json.dumps(cards_data))


@srs_bp.route('/review/<int:card_id>', methods=['POST'])
@login_required
def review_card(card_id):
    """Submit card review"""
    card = SRSCard.query.get_or_404(card_id)
    
    if card.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    quality = int(request.form.get('quality', 0))
    time_spent = int(request.form.get('time_spent', 0))
    
    # Calculate next review using SM-2
    card.calculate_next_review(quality)
    
    # Log the review
    log = SRSReviewLog(
        user_id=current_user.id,
        card_id=card.id,
        quality=quality,
        time_spent=time_spent
    )
    db.session.add(log)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'next_review': card.next_review.isoformat(),
        'interval': card.interval,
        'status': card.status
    })


@srs_bp.route('/api/due')
@login_required
def get_due_cards():
    """Get due cards count for API"""
    due_count = SRSCard.query.filter(
        SRSCard.user_id == current_user.id,
        SRSCard.next_review <= datetime.utcnow()
    ).count()
    
    return jsonify({'due_count': due_count})


@srs_bp.route('/api/stats')
@login_required
def get_stats():
    """Get SRS statistics"""
    cards = SRSCard.query.filter_by(user_id=current_user.id).all()
    
    stats = {
        'total': len(cards),
        'new': len([c for c in cards if c.status == "New"]),
        'learning': len([c for c in cards if c.status == "Learning"]),
        'mature': len([c for c in cards if c.status == "Mature"]),
        'due': len([c for c in cards if c.is_due]),
        'avg_success': sum([c.success_rate for c in cards if c.total_reviews > 0]) / max(1, len([c for c in cards if c.total_reviews > 0]))
    }
    
    return jsonify(stats)


@srs_bp.route('/card/<int:card_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_card(card_id):
    """Edit existing card"""
    card = SRSCard.query.get_or_404(card_id)
    
    if card.user_id != current_user.id:
        flash('Unauthorized', 'danger')
        return redirect(url_for('srs.index'))
    
    if request.method == 'POST':
        card.front = request.form.get('front')
        card.back = request.form.get('back')
        card.category = request.form.get('category', '')
        card.tags = request.form.get('tags', '')
        db.session.commit()
        
        flash('Card updated successfully!', 'success')
        return redirect(url_for('srs.index'))
    
    return render_template('srs/edit.html', card=card)


@srs_bp.route('/card/<int:card_id>/delete', methods=['POST'])
@login_required
def delete_card(card_id):
    """Delete card"""
    card = SRSCard.query.get_or_404(card_id)
    
    if card.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    db.session.delete(card)
    db.session.commit()
    
    flash('Card deleted!', 'success')
    return redirect(url_for('srs.index'))


@srs_bp.route('/import-flashcards')
@login_required
def import_from_notes():
    """Import flashcards from knowledge base notes"""
    from app.models.note import Note
    import json
    
    # Get notes with flashcards
    notes = Note.query.filter(
        Note.user_id == current_user.id,
        Note.flashcards.isnot(None)
    ).all()
    
    imported = 0
    for note in notes:
        try:
            flashcards = json.loads(note.flashcards)
            for fc in flashcards:
                # Check if card already exists
                existing = SRSCard.query.filter_by(
                    user_id=current_user.id,
                    front=fc.get('front', ''),
                    back=fc.get('back', '')
                ).first()
                
                if not existing:
                    card = SRSCard(
                        user_id=current_user.id,
                        front=fc.get('front', ''),
                        back=fc.get('back', ''),
                        category=note.category,
                        tags=note.tags
                    )
                    db.session.add(card)
                    imported += 1
        except:
            continue
    
    if imported > 0:
        db.session.commit()
        flash(f'Imported {imported} flashcards from your notes!', 'success')
    else:
        flash('No new flashcards to import. Create some in your knowledge base first!', 'info')
    
    return redirect(url_for('srs.index'))


@srs_bp.route('/api/generate-more', methods=['POST'])
@login_required
def generate_more_questions():
    """Generate more questions using AI"""
    try:
        from app.ai_modules.knowledge_processor import knowledge_processor
        data = request.get_json()
        content = data.get('content', '')
        num_questions = data.get('num_questions', 5)
        
        if not content:
            return jsonify({'error': 'No content provided'}), 400
        
        new_flashcards = knowledge_processor.generate_more_questions([], content, num_questions)
        return jsonify({'success': True, 'flashcards': new_flashcards, 'count': len(new_flashcards)})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@srs_bp.route('/save-ai-flashcards', methods=['POST'])
@login_required
def save_ai_flashcards():
    """Save AI generated flashcards"""
    try:
        data = request.get_json()
        flashcards = data.get('flashcards', [])
        
        if not flashcards:
            return jsonify({'error': 'No flashcards provided'}), 400
        
        saved_count = 0
        for fc in flashcards:
            card = SRSCard(
                user_id=current_user.id,
                front=fc.get('question', ''),
                back=fc.get('answer', ''),
                category='AI Generated',
                tags='ai_generated'
            )
            db.session.add(card)
            saved_count += 1
        
        db.session.commit()
        return jsonify({'success': True, 'saved_count': saved_count})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
