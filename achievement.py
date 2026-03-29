from app import db
from datetime import datetime

class Achievement(db.Model):
    """Achievement and streak model for gamification"""
    __tablename__ = 'achievements'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Achievement info
    badge_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    
    # Achievement metrics
    achievement_type = db.Column(db.String(50))  # streak, milestone, challenge, etc
    current_value = db.Column(db.Integer, default=0)
    target_value = db.Column(db.Integer)
    
    # Timestamps
    earned_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Gamification
    points = db.Column(db.Integer, default=0)
    is_completed = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        """Convert achievement to dictionary"""
        return {
            'id': self.id,
            'badge_name': self.badge_name,
            'description': self.description,
            'achievement_type': self.achievement_type,
            'current_value': self.current_value,
            'target_value': self.target_value,
            'points': self.points,
            'is_completed': self.is_completed,
            'earned_at': self.earned_at.isoformat() if self.earned_at else None
        }
    
    def __repr__(self):
        return f'<Achievement {self.badge_name}>'
