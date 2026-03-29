"""
SocketIO events for real-time group study features
"""
from flask import request
from flask_socketio import emit, join_room, leave_room, rooms
from flask_login import current_user
from app import socketio, db
from app.models.study_group import StudyGroup, GroupMember, GroupMessage
from app.models import User
from datetime import datetime
import json

# Store active timers in memory
group_timers = {}


@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    if current_user.is_authenticated:
        emit('connected', {'status': 'ok', 'user': current_user.name})
    else:
        emit('connected', {'status': 'error', 'message': 'Not authenticated'})


@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    if current_user.is_authenticated:
        # Leave all group rooms
        for room in rooms():
            if room.startswith('group_'):
                leave_room(room)


@socketio.on('join_group')
def handle_join_group(data):
    """Join a group room for real-time features"""
    if not current_user.is_authenticated:
        emit('error', {'message': 'Not authenticated'})
        return
    
    group_id = data.get('group_id')
    if not group_id:
        emit('error', {'message': 'Group ID required'})
        return
    
    # Verify user is a member
    membership = GroupMember.query.filter_by(
        group_id=group_id,
        user_id=current_user.id
    ).first()
    
    if not membership:
        emit('error', {'message': 'Not a member of this group'})
        return
    
    room_name = f'group_{group_id}'
    join_room(room_name)
    
    # Notify others in the group
    emit('user_joined', {
        'user_id': current_user.id,
        'user_name': current_user.name,
        'timestamp': datetime.utcnow().isoformat()
    }, room=room_name, include_self=False)
    
    # Send current timer state if exists
    if group_id in group_timers:
        emit('timer_sync', group_timers[group_id])
    
    emit('joined', {'status': 'ok', 'group_id': group_id})


@socketio.on('leave_group')
def handle_leave_group(data):
    """Leave a group room"""
    if not current_user.is_authenticated:
        return
    
    group_id = data.get('group_id')
    if group_id:
        room_name = f'group_{group_id}'
        leave_room(room_name)
        
        emit('user_left', {
            'user_id': current_user.id,
            'user_name': current_user.name
        }, room=room_name, include_self=False)


@socketio.on('send_message')
def handle_message(data):
    """Handle group chat messages"""
    if not current_user.is_authenticated:
        emit('error', {'message': 'Not authenticated'})
        return
    
    group_id = data.get('group_id')
    message = data.get('message', '').strip()
    
    if not group_id or not message:
        emit('error', {'message': 'Group ID and message required'})
        return
    
    # Verify membership
    membership = GroupMember.query.filter_by(
        group_id=group_id,
        user_id=current_user.id
    ).first()
    
    if not membership:
        emit('error', {'message': 'Not a member of this group'})
        return
    
    # Save message to database
    group_message = GroupMessage(
        group_id=group_id,
        user_id=current_user.id,
        message=message
    )
    db.session.add(group_message)
    db.session.commit()
    
    room_name = f'group_{group_id}'
    
    # Broadcast message to all group members
    emit('new_message', {
        'id': group_message.id,
        'user_id': current_user.id,
        'user_name': current_user.name,
        'message': message,
        'timestamp': group_message.created_at.isoformat()
    }, room=room_name)


@socketio.on('set_timer')
def handle_set_timer(data):
    """Handle timer setting - any member can set the timer"""
    if not current_user.is_authenticated:
        emit('error', {'message': 'Not authenticated'})
        return
    
    group_id = data.get('group_id')
    duration = data.get('duration')  # Duration in seconds
    timer_type = data.get('type', 'countdown')  # countdown or stopwatch
    
    if not group_id or not duration:
        emit('error', {'message': 'Group ID and duration required'})
        return
    
    # Verify membership
    membership = GroupMember.query.filter_by(
        group_id=group_id,
        user_id=current_user.id
    ).first()
    
    if not membership:
        emit('error', {'message': 'Not a member of this group'})
        return
    
    # Store timer state
    group_timers[group_id] = {
        'duration': duration,
        'remaining': duration,
        'type': timer_type,
        'status': 'running',
        'started_by': current_user.id,
        'started_by_name': current_user.name,
        'started_at': datetime.utcnow().isoformat()
    }
    
    room_name = f'group_{group_id}'
    
    # Broadcast timer to all members
    emit('timer_sync', group_timers[group_id], room=room_name)


@socketio.on('start_timer')
def handle_start_timer(data):
    """Handle timer start"""
    if not current_user.is_authenticated:
        emit('error', {'message': 'Not authenticated'})
        return
    
    group_id = data.get('group_id')
    
    if group_id in group_timers:
        group_timers[group_id]['status'] = 'running'
        room_name = f'group_{group_id}'
        emit('timer_sync', group_timers[group_id], room=room_name)


@socketio.on('pause_timer')
def handle_pause_timer(data):
    """Handle timer pause"""
    if not current_user.is_authenticated:
        emit('error', {'message': 'Not authenticated'})
        return
    
    group_id = data.get('group_id')
    
    if group_id in group_timers:
        group_timers[group_id]['status'] = 'paused'
        room_name = f'group_{group_id}'
        emit('timer_sync', group_timers[group_id], room=room_name)


@socketio.on('reset_timer')
def handle_reset_timer(data):
    """Handle timer reset"""
    if not current_user.is_authenticated:
        emit('error', {'message': 'Not authenticated'})
        return
    
    group_id = data.get('group_id')
    
    if group_id in group_timers:
        group_timers[group_id]['remaining'] = group_timers[group_id]['duration']
        group_timers[group_id]['status'] = 'stopped'
        room_name = f'group_{group_id}'
        emit('timer_sync', group_timers[group_id], room=room_name)


@socketio.on('update_timer')
def handle_update_timer(data):
    """Handle timer tick - for countdown synchronization"""
    if not current_user.is_authenticated:
        emit('error', {'message': 'Not authenticated'})
        return
    
    group_id = data.get('group_id')
    remaining = data.get('remaining')
    
    if group_id in group_timers:
        group_timers[group_id]['remaining'] = remaining
        
        if remaining <= 0:
            group_timers[group_id]['status'] = 'completed'
            room_name = f'group_{group_id}'
            emit('timer_completed', {
                'group_id': group_id,
                'started_by': group_timers[group_id]['started_by_name']
            }, room=room_name)


# WebRTC Signaling handlers
@socketio.on('webrtc_offer')
def handle_webrtc_offer(data):
    """Handle WebRTC offer for video call"""
    if not current_user.is_authenticated:
        return
    
    group_id = data.get('group_id')
    target_user_id = data.get('target_user_id')
    offer = data.get('offer')
    
    if group_id:
        room_name = f'group_{group_id}'
        emit('webrtc_offer', {
            'from_user_id': current_user.id,
            'from_user_name': current_user.name,
            'offer': offer
        }, room=room_name, include_self=False)


@socketio.on('webrtc_answer')
def handle_webrtc_answer(data):
    """Handle WebRTC answer for video call"""
    if not current_user.is_authenticated:
        return
    
    group_id = data.get('group_id')
    target_user_id = data.get('target_user_id')
    answer = data.get('answer')
    
    if group_id:
        room_name = f'group_{group_id}'
        emit('webrtc_answer', {
            'from_user_id': current_user.id,
            'from_user_name': current_user.name,
            'answer': answer
        }, room=room_name, include_self=False)


@socketio.on('webrtc_ice_candidate')
def handle_webrtc_ice_candidate(data):
    """Handle WebRTC ICE candidate"""
    if not current_user.is_authenticated:
        return
    
    group_id = data.get('group_id')
    candidate = data.get('candidate')
    
    if group_id:
        room_name = f'group_{group_id}'
        emit('webrtc_ice_candidate', {
            'from_user_id': current_user.id,
            'candidate': candidate
        }, room=room_name, include_self=False)


@socketio.on('user_video_status')
def handle_user_video_status(data):
    """Handle user turning camera/mic on/off"""
    if not current_user.is_authenticated:
        return
    
    group_id = data.get('group_id')
    video_enabled = data.get('video_enabled', False)
    audio_enabled = data.get('audio_enabled', False)
    
    if group_id:
        room_name = f'group_{group_id}'
        emit('user_video_status', {
            'user_id': current_user.id,
            'user_name': current_user.name,
            'video_enabled': video_enabled,
            'audio_enabled': audio_enabled
        }, room=room_name, include_self=False)
