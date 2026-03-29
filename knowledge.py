from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import current_user, login_required
from app import db
from app.models import Note
from app.ai_modules import knowledge_processor
from datetime import datetime
import json
import os

knowledge_bp = Blueprint('knowledge', __name__, url_prefix='/knowledge', template_folder='../templates')

@knowledge_bp.route('/')
@login_required
def library():
    """Knowledge base library"""
    notes = Note.query.filter_by(user_id=current_user.id).order_by(Note.updated_at.desc()).all()
    categories = set([n.category for n in notes if n.category])
    return render_template('knowledge/library.html', notes=notes, categories=list(categories))

@knowledge_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    """Upload PDF or text file with page support"""
    if request.method == 'POST':
        try:
            if 'file' not in request.files:
                flash('No file provided', 'error')
                return redirect(url_for('knowledge.upload'))
            
            file = request.files['file']
            if file.filename == '':
                flash('No file selected', 'error')
                return redirect(url_for('knowledge.upload'))
            
            allowed_extensions = {'pdf', 'txt', 'docx', 'md'}
            if not ('.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
                flash('File type not allowed', 'error')
                return redirect(url_for('knowledge.upload'))
            
            filename = file.filename.lower()
            title = request.form.get('title', file.filename)
            category = request.form.get('category', '')

            if filename.endswith('.pdf'):
                # Page-aware PDF
                pages = knowledge_processor.extract_pages_from_pdf(file)
                page_content_json = json.dumps(pages)
                content = '\n'.join(pages.values())
                is_indexed = True
            else:
                # Other files full text
                content = knowledge_processor.extract_text_from_file(file)
                page_content_json = '{}'
                is_indexed = False
            
            # Create note
            note = Note(
                user_id=current_user.id,
                title=title,
                content=content,
                source_file=file.filename,
                category=category,
                page_content=page_content_json,
                is_indexed=is_indexed
            )
            
            summary = knowledge_processor.generate_summary(content)
            note.summary = summary
            
            db.session.add(note)
            db.session.commit()
            
            flash(f'File uploaded! {"Indexed " + str(len(pages)) + " pages" if filename.endswith(".pdf") else "Processed"} successfully!', 'success')
            return redirect(url_for('knowledge.view_note', note_id=note.id))
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error uploading file: {str(e)}', 'error')
            return redirect(url_for('knowledge.upload'))
    
    return render_template('knowledge/upload.html')

@knowledge_bp.route('/note/<int:note_id>')
@login_required
def view_note(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('knowledge.library'))
    return render_template('knowledge/view.html', note=note)

@knowledge_bp.route('/note/<int:note_id>/chat', methods=['GET', 'POST'])
@login_required
def chat_with_note(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    if request.method == 'POST':
        try:
            data = request.get_json()
            question = data.get('question', '')
            pages = json.loads(note.page_content or '{}')
            
            answer, sources = knowledge_processor.answer_with_pages(pages, question)
            
            return jsonify({
                'success': True,
                'question': question,
                'answer': answer,
                'sources': sources,
                'total_pages': len(pages)
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    return render_template('knowledge/chat.html', note=note)

@knowledge_bp.route('/note/<int:note_id>/flashcards')
@login_required
def generate_flashcards(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('knowledge.library'))
    try:
        flashcards = knowledge_processor.generate_flashcards(note.content)
        import json
        note.flashcards = json.dumps(flashcards)
        db.session.commit()
        return render_template('knowledge/flashcards.html', note=note, flashcards=flashcards)
    except Exception as e:
        flash(f'Error generating flashcards: {str(e)}', 'error')
        return redirect(url_for('knowledge.view_note', note_id=note_id))

@knowledge_bp.route('/note/<int:note_id>/delete', methods=['POST'])
@login_required
def delete_note(note_id):
    note = Note.query.get_or_404(note_id)
    if note.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    try:
        db.session.delete(note)
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

