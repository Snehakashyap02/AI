from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import current_user, login_required
from datetime import datetime, timedelta
from app import db
from app.models import Task, FocusSession, Note, StudyPlan, Achievement

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Landing page"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    return render_template('index.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard - OPTIMIZED"""
    today = datetime.utcnow().date()
    start_of_day = datetime.combine(today, datetime.min.time())
    end_of_day = datetime.combine(today, datetime.max.time())
    
    # OPTIMIZED: Get today's tasks with single query
    today_tasks = Task.query.filter(
        Task.user_id == current_user.id,
        Task.deadline >= start_of_day,
        Task.deadline <= end_of_day,
        Task.status != 'cancelled'
    ).all()
    
    # OPTIMIZED: Get pending tasks with limit in query
    pending_tasks = Task.query.filter(
        Task.user_id == current_user.id,
        Task.status == 'pending'
    ).order_by(Task.deadline).limit(5).all()
    
    # OPTIMIZED: Get today's focus sessions
    today_sessions = FocusSession.query.filter(
        FocusSession.user_id == current_user.id,
        FocusSession.start_time >= start_of_day,
        FocusSession.start_time <= end_of_day
    ).all()
    
    # Calculate today's focus time
    today_focus_minutes = sum(s.actual_duration_minutes or 0 for s in today_sessions)
    
    # OPTIMIZED: Get recent notes with single query
    recent_notes = Note.query.filter(
        Note.user_id == current_user.id
    ).order_by(Note.updated_at.desc()).limit(3).all()
    
    # OPTIMIZED: Get active study plans
    active_plans = StudyPlan.query.filter_by(
        user_id=current_user.id, 
        is_active=True
    ).all()
    
    # OPTIMIZED: Get recent achievements
    recent_achievements = Achievement.query.filter(
        Achievement.user_id == current_user.id,
        Achievement.is_completed == True
    ).order_by(Achievement.earned_at.desc()).limit(3).all()
    
    # Calculate productivity score
    productivity_score = _calculate_productivity_score(current_user.id, today)
    
    # AI recommendations
    recommendations = _get_recommendations(current_user, pending_tasks, today_focus_minutes)
    
    # Check for birthday wish
    birthday_wish = None
    if current_user.birthday:
        if current_user.birthday.month == today.month and current_user.birthday.day == today.day:
            birthday_wish = {
                'name': current_user.name,
                'message': f"Happy Birthday, {current_user.name}! 🎂🎉 Wishing you an amazing day filled with joy and productivity!"
            }
    
    return render_template('dashboard.html',
                          today_tasks=today_tasks,
                          pending_tasks=pending_tasks,
                          today_sessions=today_sessions,
                          today_focus_minutes=today_focus_minutes,
                          recent_notes=recent_notes,
                          active_plans=active_plans,
                          recent_achievements=recent_achievements,
                          productivity_score=productivity_score,
                          recommendations=recommendations,
                          birthday_wish=birthday_wish)

def _calculate_productivity_score(user_id, date):
    """Calculate daily productivity score - OPTIMIZED"""
    start_of_day = datetime.combine(date, datetime.min.time())
    end_of_day = datetime.combine(date, datetime.max.time())
    
    # OPTIMIZED: Single query for completed tasks count
    completed_tasks = Task.query.filter(
        Task.user_id == user_id,
        Task.status == 'completed',
        Task.completed_at >= start_of_day,
        Task.completed_at <= end_of_day
    ).count()
    
    # OPTIMIZED: Single query for focus sessions
    focus_sessions = FocusSession.query.filter(
        FocusSession.user_id == user_id,
        FocusSession.start_time >= start_of_day,
        FocusSession.start_time <= end_of_day
    ).all()
    
    total_focus_hours = sum(s.actual_duration_minutes or 0 for s in focus_sessions) / 60
    
    # Calculate score (0-100)
    task_score = min(50, completed_tasks * 10)
    focus_score = min(50, total_focus_hours * 10)
    
    return min(100, task_score + focus_score)

def _get_recommendations(user, tasks, today_focus_minutes):
    """Generate AI recommendations for the day"""
    recommendations = []
    
    # Task recommendations
    if len(tasks) > 5:
        recommendations.append({
            'type': 'warning',
            'message': f'You have {len(tasks)} pending tasks. Consider prioritizing urgent ones.'
        })
    
    # Focus time recommendations
    if today_focus_minutes < user.daily_goal_hours * 60:
        remaining_minutes = (user.daily_goal_hours * 60) - today_focus_minutes
        recommendations.append({
            'type': 'info',
            'message': f'You need {int(remaining_minutes)} more minutes of focus to reach your daily goal.'
        })
    
    # Burnout detection - OPTIMIZED with single query
    week_ago = datetime.utcnow() - timedelta(days=7)
    week_tasks = Task.query.filter(
        Task.user_id == user.id,
        Task.created_at >= week_ago
    ).count()
    
    if week_tasks > 20:
        recommendations.append({
            'type': 'warning',
            'message': 'High workload detected! Remember to take breaks and manage burnout.'
        })
    else:
        recommendations.append({
            'type': 'success',
            'message': 'Your workload is healthy. Keep up the great work!'
        })
    
    return recommendations
