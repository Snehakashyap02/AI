"""
Group Study Routes for AI LifeOS
Study with friends - search, follow, and see who's online
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import User
from app.models.user_follow import UserFollow
from datetime import datetime, timedelta

group_bp = Blueprint('group_study', __name__, url_prefix='/group-study')


@group_bp.route('/')
@login_required
def index():
    """Group Study main page - show online users and followed users"""
    # Get all users (for searching)
    search_query = request.args.get('search', '')
    if search_query:
        users = User.query.filter(
            User.id != current_user.id,
            User.name.ilike(f'%{search_query}%')
        ).limit(20).all()
    else:
        users = []
    
    # Get followed users
    followed_ids = [f.following_id for f in current_user.following_rel.all()]
    followed_users = User.query.filter(User.id.in_(followed_ids)).all() if followed_ids else []
    
    # Get online users (active in last 5 minutes)
    five_minutes_ago = datetime.utcnow() - timedelta(minutes=5)
    online_users = User.query.filter(
        User.id != current_user.id,
        User.is_online == True,
        User.last_seen > five_minutes_ago
    ).all()
    
    return render_template('study/group.html',
                         users=users,
                         followed_users=followed_users,
                         online_users=online_users,
                         search_query=search_query,
                         five_minutes_ago=five_minutes_ago,
                         now=datetime.utcnow())


@group_bp.route('/search')
@login_required
def search():
    """Search for users to follow"""
    query = request.args.get('q', '')
    if len(query) < 2:
        return jsonify([])
    
    users = User.query.filter(
        User.id != current_user.id,
        User.name.ilike(f'%{query}%')
    ).limit(10).all()
    
    # Check which users are already followed
    followed_ids = [f.following_id for f in current_user.following_rel.all()]
    
    results = []
    for user in users:
        results.append({
            'id': user.id,
            'name': user.name,
            'is_online': user.is_online,
            'last_seen': user.last_seen.strftime('%H:%M') if user.last_seen else 'N/A',
            'is_following': user.id in followed_ids
        })
    
    return jsonify(results)


@group_bp.route('/follow/<int:user_id>', methods=['POST'])
@login_required
def follow(user_id):
    """Follow a user"""
    if user_id == current_user.id:
        flash('You cannot follow yourself', 'error')
        return redirect(url_for('group_study.index'))
    
    # Check if already following
    existing = UserFollow.query.filter_by(
        follower_id=current_user.id,
        following_id=user_id
    ).first()
    
    if existing:
        flash('Already following this user', 'info')
        return redirect(url_for('group_study.index'))
    
    # Create new follow
    follow = UserFollow(
        follower_id=current_user.id,
        following_id=user_id
    )
    db.session.add(follow)
    db.session.commit()
    
    flash('User followed successfully!', 'success')
    return redirect(url_for('group_study.index'))


@group_bp.route('/unfollow/<int:user_id>', methods=['POST'])
@login_required
def unfollow(user_id):
    """Unfollow a user"""
    follow = UserFollow.query.filter_by(
        follower_id=current_user.id,
        following_id=user_id
    ).first()
    
    if follow:
        db.session.delete(follow)
        db.session.commit()
        flash('Unfollowed user', 'success')
    else:
        flash('Not following this user', 'error')
    
    return redirect(url_for('group_study.index'))


@group_bp.route('/heartbeat')
@login_required
def heartbeat():
    """Update user's online status"""
    current_user.is_online = True
    current_user.last_seen = datetime.utcnow()
    db.session.commit()
    return jsonify({'status': 'ok'})


@group_bp.route('/online-status')
@login_required
def online_status():
    """Get list of online users"""
    five_minutes_ago = datetime.utcnow() - timedelta(minutes=5)
    online_users = User.query.filter(
        User.id != current_user.id,
        User.is_online == True,
        User.last_seen > five_minutes_ago
    ).all()
    
    # Get followed users who are online
    followed_ids = [f.following_id for f in current_user.following_rel.all()]
    followed_online = [u for u in online_users if u.id in followed_ids]
    
    return jsonify({
        'online_count': len(online_users),
        'online_users': [{
            'id': u.id,
            'name': u.name,
            'last_seen': u.last_seen.strftime('%H:%M') if u.last_seen else 'N/A'
        } for u in online_users],
        'followed_online': [{
            'id': u.id,
            'name': u.name,
            'last_seen': u.last_seen.strftime('%H:%M') if u.last_seen else 'N/A'
        } for u in followed_online]
    })


@group_bp.route('/set-offline', methods=['POST'])
@login_required
def set_offline():
    """Mark user as offline when leaving"""
    current_user.is_online = False
    db.session.commit()
    return jsonify({'status': 'ok'})
