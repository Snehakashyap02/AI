from flask import Blueprint, render_template, request, jsonify, redirect, url_for, flash
from flask_login import current_user, login_required
from app import db
from app.models import FocusSession, Task
from datetime import datetime

focus_bp = Blueprint('focus', __name__, url_prefix='/focus', template_folder='../templates')

@focus_bp.route('/')
@login_required
def timer():
    """Focus timer page"""
    tasks = Task.query.filter_by(user_id=current_user.id, status='pending').limit(10).all()
    
    # Calculate today's focus time
    today = datetime.utcnow().date()
    start_of_day = datetime.combine(today, datetime.min.time())
    end_of_day = datetime.combine(today, datetime.max.time())
    
    today_sessions = FocusSession.query.filter_by(user_id=current_user.id).filter(
        FocusSession.start_time.between(start_of_day, end_of_day)
    ).all()
    
    today_focus_minutes = sum([s.actual_duration_minutes or 0 for s in today_sessions])
    
    return render_template('focus/timer.html', tasks=tasks, today_focus_minutes=today_focus_minutes, today_sessions=today_sessions)

@focus_bp.route('/session/start', methods=['POST'])
@login_required
def start_session():
    """Start a focus session"""
    try:
        data = request.get_json()
        
        session = FocusSession(
            user_id=current_user.id,
            task_id=data.get('task_id'),
            duration_minutes=data.get('duration', 25)
        )
        
        db.session.add(session)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'session_id': session.id,
            'start_time': session.start_time.isoformat()
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@focus_bp.route('/session/<int:session_id>/end', methods=['POST'])
@login_required
def end_session(session_id):
    """End a focus session"""
    session = FocusSession.query.get_or_404(session_id)
    
    if session.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        data = request.get_json()
        
        session.end_session(
            completed=data.get('completed', True),
            interruptions=data.get('interruptions', 0)
        )
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'actual_duration': session.actual_duration_minutes,
            'focus_score': session.focus_score
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@focus_bp.route('/session/<int:session_id>/delete', methods=['POST'])
@login_required
def delete_session(session_id):
    """Delete a focus session"""
    session = FocusSession.query.get_or_404(session_id)
    
    if session.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        db.session.delete(session)
        db.session.commit()
        
        return jsonify({'success': True})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@focus_bp.route('/history')
@login_required
def history():
    """View focus session history"""
    sessions = FocusSession.query.filter_by(user_id=current_user.id).order_by(
        FocusSession.start_time.desc()
    ).all()
    
    return render_template('focus/history.html', sessions=sessions)

@focus_bp.route('/stats')
@login_required
def stats():
    """View focus statistics"""
    from datetime import timedelta
    
    # Get sessions from last 30 days
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    sessions = FocusSession.query.filter_by(user_id=current_user.id).filter(
        FocusSession.start_time > thirty_days_ago
    ).order_by(FocusSession.start_time.desc()).all()
    
    # Calculate statistics
    total_sessions = len(sessions)
    total_minutes = sum([s.actual_duration_minutes or 0 for s in sessions])
    average_focus_score = sum([s.focus_score or 0 for s in sessions]) / max(1, total_sessions)
    completed_sessions = sum(1 for s in sessions if s.completed)
    
    stats = {
        'total_sessions': total_sessions,
        'total_hours': round(total_minutes / 60, 2),
        'average_focus_score': round(average_focus_score, 2),
        'completed_sessions': completed_sessions,
        'completion_rate': round((completed_sessions / max(1, total_sessions)) * 100, 2)
    }
    
    # Prepare data for chart - convert to serializable format
    session_dates = []
    session_hours = []
    for s in sessions:
        if s.start_time:
            session_dates.append(s.start_time.strftime('%Y-%m-%d'))
        if s.actual_duration_minutes:
            session_hours.append(round(s.actual_duration_minutes / 60, 2))
    
    return render_template('focus/stats.html', stats=stats, sessions=sessions, 
                          session_dates=session_dates, session_hours=session_hours)

