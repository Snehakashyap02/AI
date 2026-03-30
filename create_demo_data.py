from app import create_app, db
from app.models import User, Task, FocusSession, Note, StudyPlan
from app.models.task import TaskPriority, TaskStatus, TaskDifficulty
from datetime import datetime, timedelta
import os

app = create_app()
with app.app_context():
    # Ensure user 1
    user = User.query.get(1)
    if not user:
        user = User(name='Guest', email='guest@demo.com')
        user.set_password('guest123')
        db.session.add(user)
        db.session.commit()
    
    # Demo Tasks
    tasks = [
        {'title': 'Review Python Flask Concepts', 'priority': 'high', 'status': 'pending', 'deadline': datetime.now() + timedelta(days=1)},
        {'title': 'Complete AI Knowledge Base Notes', 'priority': 'medium', 'status': 'completed', 'deadline': datetime.now() - timedelta(days=1)},
        {'title': '25min Focus Session - SRS Review', 'priority': 'low', 'status': 'pending'},
        {'title': 'Study Group Meeting Prep', 'priority': 'urgent', 'status': 'pending', 'deadline': datetime.now() + timedelta(hours=3)},
        {'title': 'Update Daily Goals', 'priority': 'medium', 'status': 'pending'},
    ]
    
    for t in tasks:
        existing = Task.query.filter_by(user_id=1, title=t['title']).first()
        if not existing:
            task = Task(
                user_id=1,
                title=t['title'],
                priority=t.get('priority', 'medium'),
                status=t.get('status', 'pending'),
                deadline=t.get('deadline'),
                difficulty='medium'
            )
            db.session.add(task)
    
    # Demo Focus Sessions
    demo_sessions = [
        {'start_time': datetime.now() - timedelta(hours=2), 'actual_duration_minutes': 25},
        {'start_time': datetime.now() - timedelta(hours=5), 'actual_duration_minutes': 50},
    ]
    for s in demo_sessions:
        existing = FocusSession.query.filter(FocusSession.user_id==1, FocusSession.start_time==s['start_time']).first()
        if not existing:
            session = FocusSession(
                user_id=1,
                start_time=s['start_time'],
                actual_duration_minutes=s['actual_duration_minutes']
            )
            db.session.add(session)
    
    db.session.commit()
    print("Demo data created for Guest user (ID=1)!")

print("Run this: python create_demo_data.py")

