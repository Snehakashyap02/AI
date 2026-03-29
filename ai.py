from flask import Blueprint, render_template, jsonify, request
from flask_login import current_user, login_required
from app.models import Task, FocusSession, Achievement
from datetime import datetime, timedelta
from app.ai_modules.knowledge_processor import knowledge_processor

ai_bp = Blueprint('ai', __name__, url_prefix='/ai', template_folder='../templates')

@ai_bp.route('/assistant')
@login_required
def assistant():
    """AI Assistant dashboard"""
    return render_template('ai/assistant.html')

@ai_bp.route('/api/recommendations')
@login_required
def get_recommendations():
    """Get AI-powered recommendations"""
    today = datetime.utcnow().date()
    start_of_day = datetime.combine(today, datetime.min.time())
    end_of_day = datetime.combine(today, datetime.max.time())
    
    # Get today's tasks
    pending_tasks = Task.query.filter_by(user_id=current_user.id, status='pending').all()
    completed_today = Task.query.filter_by(user_id=current_user.id, status='completed').filter(
        Task.completed_at.between(start_of_day, end_of_day)
    ).count()
    
    # Get today's focus sessions
    today_sessions = FocusSession.query.filter_by(user_id=current_user.id).filter(
        FocusSession.start_time.between(start_of_day, end_of_day)
    ).all()
    
    today_focus_hours = sum([s.actual_duration_minutes or 0 for s in today_sessions]) / 60
    
    recommendations = []
    
    # Task recommendations
    urgent_tasks = [t for t in pending_tasks if t.priority == 'urgent']
    if urgent_tasks:
        recommendations.append({
            'type': 'urgent',
            'icon': '⚡',
            'title': 'Urgent Tasks',
            'message': f'You have {len(urgent_tasks)} urgent task(s). Complete them as soon as possible!',
            'action': 'View Tasks'
        })
    
    # Focus time recommendation
    goal_hours = current_user.daily_goal_hours
    if today_focus_hours < goal_hours / 2:
        remaining_hours = goal_hours - today_focus_hours
        recommendations.append({
            'type': 'focus',
            'icon': '🎯',
            'title': 'Focus Time',
            'message': f'You need {int(remaining_hours)} more hours of focus. Start a Pomodoro session!',
            'action': 'Start Focus Timer'
        })
    
    # Completion rate
    if completed_today > 0:
        recommendations.append({
            'type': 'success',
            'icon': '✅',
            'title': 'Great Progress!',
            'message': f'You completed {completed_today} task(s) today. Keep up the momentum!',
            'action': 'View Progress'
        })
    
    # Break reminder
    if today_focus_hours > (goal_hours * 0.8):
        recommendations.append({
            'type': 'info',
            'icon': '☕',
            'title': 'Take a Break',
            'message': 'You have reached most of your daily goal. Take a break and relax!',
            'action': 'View Stats'
        })
    
    return jsonify(recommendations)

@ai_bp.route('/api/productivity-score')
@login_required
def get_productivity_score():
    """Calculate productivity score with streak tracking"""
    today = datetime.utcnow().date()
    
    # Calculate current streak
    streak = _calculate_streak(current_user.id)
    
    # Calculate score
    start_of_day = datetime.combine(today, datetime.min.time())
    end_of_day = datetime.combine(today, datetime.max.time())
    
    completed_tasks = Task.query.filter_by(user_id=current_user.id, status='completed').filter(
        Task.completed_at.between(start_of_day, end_of_day)
    ).count()
    
    sessions = FocusSession.query.filter_by(user_id=current_user.id).filter(
        FocusSession.start_time.between(start_of_day, end_of_day)
    ).all()
    
    focus_hours = sum([s.actual_duration_minutes or 0 for s in sessions]) / 60
    goal_hours = current_user.daily_goal_hours
    
    # Calculate score (0-100)
    task_score = min(50, completed_tasks * 10)
    focus_score = min(50, (focus_hours / goal_hours) * 50)
    
    total_score = min(100, task_score + focus_score)
    
    # Determine level
    if total_score >= 80:
        level = 'Excellent'
    elif total_score >= 60:
        level = 'Good'
    elif total_score >= 40:
        level = 'Fair'
    else:
        level = 'Needs Improvement'
    
    return jsonify({
        'score': round(total_score, 2),
        'level': level,
        'streak': streak,
        'completed_tasks': completed_tasks,
        'focus_hours': round(focus_hours, 2),
        'goal_hours': goal_hours
    })

def _calculate_streak(user_id):
    """Calculate consecutive days of productivity"""
    today = datetime.utcnow().date()
    streak = 0
    
    for i in range(365):  # Check up to 1 year
        check_date = today - timedelta(days=i)
        start_of_day = datetime.combine(check_date, datetime.min.time())
        end_of_day = datetime.combine(check_date, datetime.max.time())
        
        # Check if user completed any task or had a focus session
        completed_task = Task.query.filter_by(user_id=user_id, status='completed').filter(
            Task.completed_at.between(start_of_day, end_of_day)
        ).first()
        
        focus_session = FocusSession.query.filter_by(user_id=user_id).filter(
            FocusSession.start_time.between(start_of_day, end_of_day),
            FocusSession.completed == True
        ).first()
        
        if completed_task or focus_session:
            streak += 1
        else:
            break
    
    return streak

@ai_bp.route('/api/insights')
@login_required
def get_insights():
    """Get personalized insights and analytics"""
    week_ago = datetime.utcnow() - timedelta(days=7)
    
    # Weekly statistics
    week_tasks = Task.query.filter_by(user_id=current_user.id).filter(
        Task.created_at > week_ago
    ).count()
    
    week_completed = Task.query.filter_by(user_id=current_user.id, status='completed').filter(
        Task.completed_at > week_ago
    ).count()
    
    week_sessions = FocusSession.query.filter_by(user_id=current_user.id).filter(
        FocusSession.start_time > week_ago
    ).all()
    
    week_focus_hours = sum([s.actual_duration_minutes or 0 for s in week_sessions]) / 60
    
    insights = {
        'weekly_tasks_created': week_tasks,
        'weekly_tasks_completed': week_completed,
        'completion_rate': round((week_completed / max(1, week_tasks)) * 100, 2),
        'weekly_focus_hours': round(week_focus_hours, 2),
        'average_daily_focus': round(week_focus_hours / 7, 2),
        'most_productive_day': _get_most_productive_day(current_user.id)
    }
    
    return jsonify(insights)

def _get_most_productive_day(user_id):
    """Find the most productive day of the week"""
    from collections import defaultdict
    
    week_ago = datetime.utcnow() - timedelta(days=7)
    
    sessions = FocusSession.query.filter_by(user_id=user_id).filter(
        FocusSession.start_time > week_ago
    ).all()
    
    day_totals = defaultdict(int)
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    for session in sessions:
        day_of_week = session.start_time.weekday()
        day_totals[day_of_week] += session.actual_duration_minutes or 0
    
    if day_totals:
        most_productive = max(day_totals.items(), key=lambda x: x[1])[0]
        return days[most_productive]
    
    return 'Not yet determined'

@ai_bp.route('/api/agent', methods=['POST'])
@login_required
def ai_lifeos_agent():
    """
    Lightweight AI agent for NeuroFlow.

    It reads the user's recent tasks and focus data, builds a textual
    "snapshot", and then uses the simple KnowledgeProcessor question‑answering
    logic to pick the most relevant parts of that snapshot as a reply.
    """
    data = request.get_json(silent=True) or {}
    question = (data.get('message') or data.get('question') or '').strip()

    if not question:
        return jsonify({
            'ok': False,
            'answer': "Ask me something about your tasks, focus time, or weekly progress."
        }), 400

    # Build a compact knowledge string about this user
    today = datetime.utcnow().date()
    week_ago = datetime.utcnow() - timedelta(days=7)

    tasks = Task.query.filter_by(user_id=current_user.id).order_by(Task.created_at.desc()).limit(50).all()
    focus_sessions = FocusSession.query.filter_by(user_id=current_user.id).order_by(FocusSession.start_time.desc()).limit(50).all()

    lines = []
    lines.append(f"User {current_user.id} productivity snapshot.")
    lines.append(f"Daily focus goal hours: {getattr(current_user, 'daily_goal_hours', 0)}.")

    # Task overview
    total_tasks = len(tasks)
    completed_tasks = len([t for t in tasks if t.status == 'completed'])
    pending_tasks = [t for t in tasks if t.status != 'completed']
    urgent_tasks = [t for t in pending_tasks if getattr(t, 'priority', '') in ('urgent', 'high')]

    lines.append(f"In the last {min(7, total_tasks) if total_tasks else 0} days there are {total_tasks} recent tasks.")
    lines.append(f"{completed_tasks} of those tasks are completed and {len(pending_tasks)} are still pending.")

    if urgent_tasks:
        titles = ', '.join([t.title for t in urgent_tasks[:5]])
        lines.append(f"High priority tasks include: {titles}.")

    # Recent focus
    recent_sessions = [s for s in focus_sessions if s.start_time >= week_ago]
    total_focus_minutes = sum((s.actual_duration_minutes or 0) for s in recent_sessions)
    lines.append(f"In the last 7 days you logged about {int(total_focus_minutes)} minutes of focus time.")

    # Simple day breakdown
    day_buckets = {}
    for s in recent_sessions:
        d = s.start_time.date()
        day_buckets.setdefault(d, 0)
        day_buckets[d] += s.actual_duration_minutes or 0
    if day_buckets:
        best_day = max(day_buckets.items(), key=lambda x: x[1])[0]
        lines.append(f"Your strongest day this week was {best_day.isoformat()} in terms of focus minutes.")

    # Include a short headline list of very recent tasks
    if tasks:
        lines.append("Most recent tasks:")
        for t in tasks[:8]:
            status = t.status
            priority = getattr(t, 'priority', 'normal')
            deadline = t.deadline.isoformat() if getattr(t, 'deadline', None) else "no deadline"
            lines.append(f"- {t.title} (status: {status}, priority: {priority}, deadline: {deadline})")

    knowledge_text = "\n".join(lines)

    # Use the existing simple QA logic to pick relevant parts
    raw_answer = knowledge_processor.answer_question(knowledge_text, question)

    # If no answer from content, try general knowledge
    if not raw_answer:
        general_answer = knowledge_processor.get_general_answer(question)
        if general_answer:
            answer = general_answer
        else:
            # Fallback to friendly response
            answer = "I can help you with tasks, focus sessions, productivity tips, and more! Try asking me about your tasks, focus time, or productivity score."
    else:
        # Add a small friendly wrapper so it feels like an agent
        answer = f"Based on your current NeuroFlow data: {raw_answer}"

    return jsonify({
        'ok': True,
        'answer': answer
    })
