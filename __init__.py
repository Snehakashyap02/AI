from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_mail import Mail
from flask_socketio import SocketIO
from config import config
import os

db = SQLAlchemy()
login_manager = LoginManager()
mail = Mail()
socketio = SocketIO()

def create_app(config_name='development'):
    """Application factory"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*")
    # login_manager.login_view = 'auth.login'
    # login_manager.login_message = 'Please log in to access this page.'
    
    # Create upload folder if it doesn't exist
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])
    
    # Register blueprints
    from app.routes import auth_bp, main_bp, task_bp, focus_bp, knowledge_bp, study_bp, ai_bp, srs_bp, soundscape_bp
    from app.routes.group_study import group_bp
    from app.routes.study_groups import study_groups_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(task_bp)
    app.register_blueprint(focus_bp)
    app.register_blueprint(knowledge_bp)
    app.register_blueprint(study_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(srs_bp)
    app.register_blueprint(soundscape_bp)
    app.register_blueprint(group_bp)
    app.register_blueprint(study_groups_bp)
    
    # Import socket events after blueprints are registered
    from app import socket_events
    
    # Create database tables
    with app.app_context():
        from app.models import User, Task, FocusSession, Note, StudyPlan, Achievement
        from app.models.srs import SRSCard, SRSReviewLog
        from app.models.soundscape import Soundscape
        from app.models.study_group import StudyGroup, GroupMember, GroupMessage, GroupNote, GroupTask
        db.create_all()
    
    # Load user for login manager
    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return User.query.get(int(user_id))
    
    # Guest user for no-login mode
    class GuestUserMixin:
        id = 1
        name = 'Guest'
        daily_goal_hours = 4.0
        theme = 'dark'
        birthday = None
        is_authenticated = True
        is_active = True
        is_anonymous = False
        
        def is_authenticated(self):
            return True
        
        def is_active(self):
            return True
        
        def is_anonymous(self):
            return False
        
        def get_id(self):
            return 1
    
    # Ensure demo user exists
    with app.app_context():
        from app.models import User
        demo_user = User.query.get(1)
        if demo_user is None:
            demo_user = User(name='Guest', email='guest@demo.com')
            demo_user.set_password('guest123')
            db.session.add(demo_user)
            db.session.commit()
    
    # Monkey patch current_user to always have a user - AFTER app context
    def patched_get_current_user():
        from flask_login import current_user
        user = current_user._get_current_object()
        if user is None or not hasattr(user, 'id'):
            return GuestUserMixin()
        return user
    
    # Safe patch after login_manager fully initialized
    from flask_login.utils import _get_user
    original_get_user = _get_user
    def patched_get_user():
        return patched_get_current_user()
    _get_user = patched_get_user
    
    return app
