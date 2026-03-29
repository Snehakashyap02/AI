from app import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class User(UserMixin, db.Model):
    """User model for authentication and profile management"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Profile information
    bio = db.Column(db.Text)
    daily_goal_hours = db.Column(db.Float, default=4.0)
    theme = db.Column(db.String(20), default='dark')  # light or dark
    notifications_enabled = db.Column(db.Boolean, default=True)
    birthday = db.Column(db.Date, nullable=True)  # Birthday field
    
    # Online status for group study
    is_online = db.Column(db.Boolean, default=False)
    last_seen = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    tasks = db.relationship('Task', backref='user', lazy=True, cascade='all, delete-orphan')
    focus_sessions = db.relationship('FocusSession', backref='user', lazy=True, cascade='all, delete-orphan')
    notes = db.relationship('Note', backref='user', lazy=True, cascade='all, delete-orphan')
    study_plans = db.relationship('StudyPlan', backref='user', lazy=True, cascade='all, delete-orphan')
    achievements = db.relationship('Achievement', backref='user', lazy=True, cascade='all, delete-orphan')
    
    # Follow relationships - uses UserFollow table
    followers = db.relationship(
        'UserFollow',
        foreign_keys='UserFollow.following_id',
        backref='following_user',
        lazy='dynamic'
    )
    following_rel = db.relationship(
        'UserFollow',
        foreign_keys='UserFollow.follower_id',
        backref='follower_user',
        lazy='dynamic'
    )
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert user to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'email': self.email,
            'created_at': self.created_at.isoformat(),
            'bio': self.bio,
            'daily_goal_hours': self.daily_goal_hours,
            'theme': self.theme
        }
    
    def __repr__(self):
        return f'<User {self.email}>'
