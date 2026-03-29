from app import db
from datetime import datetime, timedelta
import json

class StudyPlan(db.Model):
    """Study plan model for AI study planner"""
    __tablename__ = 'study_plans'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Plan properties
    title = db.Column(db.String(200), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    
    # Study configuration
    deadline = db.Column(db.DateTime, nullable=False)
    difficulty_level = db.Column(db.String(20))  # easy, medium, hard, expert
    daily_available_hours = db.Column(db.Float, nullable=False)
    
    # Generated schedule
    schedule = db.Column(db.Text)  # JSON format: day -> [tasks]
    
    # Progress tracking
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    
    is_active = db.Column(db.Boolean, default=True)
    progress_percentage = db.Column(db.Float, default=0)
    
    def generate_study_schedule(self):
        """Generate optimized daily study schedule"""
        # Calculate total days available
        days_available = (self.deadline - datetime.utcnow()).days
        
        if days_available <= 0:
            return None
        
        # Difficulty multiplier
        difficulty_multipliers = {
            'easy': 1.0,
            'medium': 1.5,
            'hard': 2.0,
            'expert': 2.5
        }
        
        multiplier = difficulty_multipliers.get(self.difficulty_level, 1.5)
        total_hours_needed = days_available * self.daily_available_hours * multiplier
        
        # Create daily schedule
        schedule = {}
        daily_allocation = self.daily_available_hours
        
        for day in range(days_available):
            current_date = (datetime.utcnow() + timedelta(days=day)).strftime('%Y-%m-%d')
            
            # Calculate session duration (break into 25-min pomodoros + breaks)
            sessions = int(daily_allocation * 60 / 30)  # 30 min per session (25 focus + 5 break)
            
            schedule[current_date] = {
                'sessions': sessions,
                'total_minutes': int(daily_allocation * 60),
                'topics': self._assign_topics(day, days_available)
            }
        
        self.schedule = json.dumps(schedule)
        return schedule
    
    def _assign_topics(self, day, total_days):
        """Assign topics for each day based on urgency"""
        # Distribute topic coverage across days
        topics = f"{self.subject} - Day {day + 1} of {total_days}"
        return [topics]
    
    def to_dict(self):
        """Convert study plan to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'subject': self.subject,
            'deadline': self.deadline.isoformat(),
            'difficulty_level': self.difficulty_level,
            'daily_available_hours': self.daily_available_hours,
            'is_active': self.is_active,
            'progress_percentage': self.progress_percentage,
            'created_at': self.created_at.isoformat(),
            'schedule': json.loads(self.schedule) if self.schedule else {}
        }
    
    def __repr__(self):
        return f'<StudyPlan {self.title}>'
