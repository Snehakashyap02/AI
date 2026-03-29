from app import db
from datetime import datetime

class FocusSession(db.Model):
    """Focus session model for Pomodoro timer and productivity tracking"""
    __tablename__ = 'focus_sessions'
    __table_args__ = (
        db.Index('idx_focus_user_start', 'user_id', 'start_time'),
    )
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'))
    
    # Session properties
    duration_minutes = db.Column(db.Integer, default=25)
    actual_duration_minutes = db.Column(db.Integer, default=0)
    completed = db.Column(db.Boolean, default=False, index=True)
    
    # Timestamps
    start_time = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    end_time = db.Column(db.DateTime)
    
    # Additional metadata
    focus_score = db.Column(db.Float)
    interruptions = db.Column(db.Integer, default=0)
    notes = db.Column(db.Text)
    
    def end_session(self, completed=True, interruptions=0):
        """End the focus session"""
        self.end_time = datetime.utcnow()
        self.completed = completed
        self.interruptions = interruptions
        
        # Calculate actual duration
        if self.end_time and self.start_time:
            delta = self.end_time - self.start_time
            self.actual_duration_minutes = int(delta.total_seconds() / 60)
            
            # Calculate focus score
            expected_duration = self.duration_minutes
            actual_duration = self.actual_duration_minutes
            
            if completed:
                focus_score = min(100, (actual_duration / expected_duration) * 100)
                focus_score -= (interruptions * 5)
                self.focus_score = max(0, focus_score)
            else:
                self.focus_score = (actual_duration / expected_duration) * 70
    
    def to_dict(self):
        """Convert session to dictionary"""
        return {
            'id': self.id,
            'duration_minutes': self.duration_minutes,
            'actual_duration_minutes': self.actual_duration_minutes,
            'completed': self.completed,
            'start_time': self.start_time.isoformat(),
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'focus_score': self.focus_score,
            'interruptions': self.interruptions
        }
    
    def __repr__(self):
        return f'<FocusSession {self.id} - {self.actual_duration_minutes}min>'
