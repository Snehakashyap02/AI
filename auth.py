from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, current_user
from app import db, mail
from app.models import User
from werkzeug.security import generate_password_hash, check_password_hash
from flask_mail import Message
from datetime import datetime

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/signup', methods=['GET', 'POST'])
def signup():
    """User registration"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        # Validation
        if not all([name, email, password]):
            flash('All fields are required', 'error')
            return redirect(url_for('auth.signup'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters', 'error')
            return redirect(url_for('auth.signup'))
        
        # Check if user exists
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('auth.signup'))
        
        # Create user
        try:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            
            # Send signup email notification
            try:
                msg = Message(
                    subject='Welcome to StudyHub!',
                    recipients=[email],
                    html=f"""
                    <div style="background-color: #0a0e27; color: #e0e0e0; padding: 20px; border-radius: 10px; font-family: Arial, sans-serif;">
                        <h2 style="color: #00d4ff;"><i>🎉 Welcome to StudyHub!</i></h2>
                        <p>Hi <strong>{name}</strong>,</p>
                        <p>Your account has been successfully created! 🎊</p>
                        <p style="color: #00ff88;">You're all set to boost your learning with our powerful features:</p>
                        <ul style="color: #e0e0e0;">
                            <li>✨ Intelligent Task Management</li>
                            <li>⏱️ Smart Focus Timer (Pomodoro)</li>
                            <li>📚 AI-Powered Knowledge Base</li>
                            <li>📖 Study Planner with Optimization</li>
                            <li>📊 Advanced Analytics Dashboard</li>
                            <li>🤖 Personalized AI Assistant</li>
                        </ul>
                        <p>Account Details:</p>
                        <p>Email: <strong>{email}</strong></p>
                        <p>Registration Date: <strong>{datetime.now().strftime('%B %d, %Y at %I:%M %p')}</strong></p>
                        <p style="color: #00d4ff; margin-top: 20px;">Get started now and transform your learning journey! 🚀</p>
                        <p>Best regards,<br><strong>StudyHub Team</strong></p>
                    </div>
                    """
                )
                mail.send(msg)
            except Exception as e:
                print(f"Failed to send signup email: {e}")
            
            # Auto-login the user
            login_user(user)
            session.permanent = True
            flash(f'Account created! Welcome {name}! 🎉', 'success')
            return redirect(url_for('main.dashboard'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating account: {str(e)}', 'error')
            return redirect(url_for('auth.signup'))
    
    # Use the bright, animated signup screen
    return render_template('auth/signup_new.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    
    if request.method == 'POST':
        user_input = request.form.get('user_input', '').strip()
        password = request.form.get('password', '')
        remember = request.form.get('remember', False)
        
        if not user_input or not password:
            flash('Email/Username and password are required', 'error')
            return redirect(url_for('auth.login'))
        
        # Check by email or username
        user = User.query.filter((User.email == user_input) | (User.name == user_input)).first()
        
        if user and user.check_password(password):
            login_user(user, remember=remember)
            session.permanent = True
            
            # Send login email notification
            try:
                msg = Message(
                    subject='Login Notification - StudyHub',
                    recipients=[user.email],
                    html=f"""
                    <div style="background-color: #0a0e27; color: #e0e0e0; padding: 20px; border-radius: 10px; font-family: Arial, sans-serif;">
                        <h2 style="color: #00d4ff;"><i>🔐 Login Successful</i></h2>
                        <p>Hi <strong>{user.name}</strong>,</p>
                        <p style="color: #00ff88;">You have successfully logged into your StudyHub account!</p>
                        <p>Login Details:</p>
                        <ul style="color: #e0e0e0;">
                            <li>📧 Email: <strong>{user.email}</strong></li>
                            <li>⏰ Time: <strong>{datetime.now().strftime('%B %d, %Y at %I:%M %p')}</strong></li>
                            <li>🌐 IP Address: <strong>{request.remote_addr}</strong></li>
                        </ul>
                        <p style="color: #ffc107; margin-top: 20px;">⚠️ <strong>Security Tip:</strong> If you didn't log in, please change your password immediately.</p>
                        <p style="color: #e0e0e0;">Ready to sink into flow? Start exploring all features! 🚀</p>
                        <p>Best regards,<br><strong>NeuroFlow Team</strong></p>
                    </div>
                    """
                )
                mail.send(msg)
            except Exception as e:
                print(f"Failed to send login email: {e}")
            
            flash(f'Welcome back, {user.name}! 👋', 'success')
            return redirect(url_for('main.dashboard'))
        else:
            flash('Invalid email/username or password', 'error')
    
    # Use the bright, animated login screen
    return render_template('auth/login_new.html')

@auth_bp.route('/logout')
def logout():
    """User logout"""
    logout_user()
    flash('You have been logged out', 'success')
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile')
def profile():
    """User profile"""
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    
    return render_template('auth/profile.html', user=current_user)

@auth_bp.route('/profile/update', methods=['POST'])
def update_profile():
    """Update user profile"""
    if not current_user.is_authenticated:
        return redirect(url_for('auth.login'))
    
    try:
        current_user.name = request.form.get('name', current_user.name)
        current_user.bio = request.form.get('bio', current_user.bio)
        current_user.daily_goal_hours = float(request.form.get('daily_goal_hours', current_user.daily_goal_hours))
        current_user.theme = request.form.get('theme', current_user.theme)
        current_user.notifications_enabled = request.form.get('notifications', False) == 'on'
        
        # Handle birthday
        birthday_str = request.form.get('birthday', '')
        if birthday_str:
            try:
                current_user.birthday = datetime.strptime(birthday_str, '%Y-%m-%d').date()
            except ValueError:
                pass
        
        db.session.commit()
        flash('Profile updated successfully', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating profile: {str(e)}', 'error')
    
    return redirect(url_for('auth.profile'))
