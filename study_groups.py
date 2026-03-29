"""
Study Groups Routes for AI LifeOS
Private study groups with invite codes
"""
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.study_group import StudyGroup, GroupMember, GroupMessage, GroupNote, GroupTask
from app.models import User
from datetime import datetime

study_groups_bp = Blueprint('study_groups', __name__, url_prefix='/study-groups')


@study_groups_bp.route('/')
@login_required
def index():
    """List all groups the user is a member of"""
    memberships = GroupMember.query.filter_by(user_id=current_user.id).all()
    groups = [m.group for m in memberships]
    return render_template('study_groups/index.html', groups=groups)


@study_groups_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Create a new study group"""
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        
        if not name:
            flash('Group name is required', 'error')
            return redirect(url_for('study_groups.create'))
        
        # Generate unique invite code
        invite_code = StudyGroup.generate_invite_code()
        
        # Create group
        group = StudyGroup(
            name=name,
            description=description,
            invite_code=invite_code,
            created_by=current_user.id
        )
        db.session.add(group)
        db.session.flush()
        
        # Add creator as admin member
        member = GroupMember(
            group_id=group.id,
            user_id=current_user.id,
            role='admin'
        )
        db.session.add(member)
        db.session.commit()
        
        flash(f'Group created! Invite code: {invite_code}', 'success')
        return redirect(url_for('study_groups.view', group_id=group.id))
    
    return render_template('study_groups/create.html')


@study_groups_bp.route('/join', methods=['GET', 'POST'])
@login_required
def join():
    """Join a group using invite code"""
    if request.method == 'POST':
        invite_code = request.form.get('invite_code', '').upper().strip()
        
        if not invite_code:
            flash('Invite code is required', 'error')
            return redirect(url_for('study_groups.join'))
        
        # Find group by invite code
        group = StudyGroup.query.filter_by(invite_code=invite_code).first()
        
        if not group:
            flash('Invalid invite code', 'error')
            return redirect(url_for('study_groups.join'))
        
        # Check if already a member
        existing = GroupMember.query.filter_by(
            group_id=group.id,
            user_id=current_user.id
        ).first()
        
        if existing:
            flash('You are already a member of this group', 'info')
            return redirect(url_for('study_groups.view', group_id=group.id))
        
        # Add as member
        member = GroupMember(
            group_id=group.id,
            user_id=current_user.id,
            role='member'
        )
        db.session.add(member)
        db.session.commit()
        
        flash(f'Joined {group.name}!', 'success')
        return redirect(url_for('study_groups.view', group_id=group.id))
    
    return render_template('study_groups/join.html')


@study_groups_bp.route('/<int:group_id>')
@login_required
def view(group_id):
    """View group details"""
    group = StudyGroup.query.get_or_404(group_id)
    
    # Check membership
    membership = GroupMember.query.filter_by(
        group_id=group_id,
        user_id=current_user.id
    ).first()
    
    if not membership:
        flash('You are not a member of this group', 'error')
        return redirect(url_for('study_groups.index'))
    
    # Get members
    members = GroupMember.query.filter_by(group_id=group_id).all()
    
    # Get recent messages
    messages = GroupMessage.query.filter_by(group_id=group_id).order_by(
        GroupMessage.created_at.desc()
    ).limit(50).all()
    messages = list(reversed(messages))
    
    # Get shared notes
    notes = GroupNote.query.filter_by(group_id=group_id).order_by(
        GroupNote.updated_at.desc()
    ).all()
    
    # Get shared tasks
    tasks = GroupTask.query.filter_by(group_id=group_id).order_by(
        GroupTask.created_at.desc()
    ).all()
    
    return render_template('study_groups/view.html',
                         group=group,
                         members=members,
                         messages=messages,
                         notes=notes,
                         tasks=tasks,
                         membership=membership)


@study_groups_bp.route('/<int:group_id>/invite')
@login_required
def invite(group_id):
    """Get group invite link"""
    group = StudyGroup.query.get_or_404(group_id)
    
    # Check membership
    membership = GroupMember.query.filter_by(
        group_id=group_id,
        user_id=current_user.id
    ).first()
    
    if not membership:
        flash('You are not a member of this group', 'error')
        return redirect(url_for('study_groups.index'))
    
    invite_link = url_for('study_groups.join', _external=True) + f'?code={group.invite_code}'
    
    return jsonify({
        'group_name': group.name,
        'invite_code': group.invite_code,
        'invite_link': invite_link
    })


@study_groups_bp.route('/<int:group_id>/leave', methods=['POST'])
@login_required
def leave(group_id):
    """Leave a group"""
    group = StudyGroup.query.get_or_404(group_id)
    
    membership = GroupMember.query.filter_by(
        group_id=group_id,
        user_id=current_user.id
    ).first()
    
    if not membership:
        flash('You are not a member of this group', 'error')
        return redirect(url_for('study_groups.index'))
    
    # Prevent creator from leaving (must delete group instead)
    if group.created_by == current_user.id:
        flash('Group creator cannot leave. Delete the group instead.', 'error')
        return redirect(url_for('study_groups.view', group_id=group_id))
    
    db.session.delete(membership)
    db.session.commit()
    
    flash('You have left the group', 'success')
    return redirect(url_for('study_groups.index'))


@study_groups_bp.route('/<int:group_id>/delete', methods=['POST'])
@login_required
def delete(group_id):
    """Delete a group (admin only)"""
    group = StudyGroup.query.get_or_404(group_id)
    
    if group.created_by != current_user.id:
        flash('Only the group creator can delete it', 'error')
        return redirect(url_for('study_groups.view', group_id=group_id))
    
    db.session.delete(group)
    db.session.commit()
    
    flash('Group deleted successfully', 'success')
    return redirect(url_for('study_groups.index'))


# API endpoints for notes
@study_groups_bp.route('/<int:group_id>/notes/add', methods=['POST'])
@login_required
def add_note(group_id):
    """Add a shared note to the group"""
    group = StudyGroup.query.get_or_404(group_id)
    
    # Check membership
    membership = GroupMember.query.filter_by(
        group_id=group_id,
        user_id=current_user.id
    ).first()
    
    if not membership:
        return jsonify({'error': 'Not a member'}), 403
    
    title = request.form.get('title')
    content = request.form.get('content')
    
    if not title:
        return jsonify({'error': 'Title is required'}), 400
    
    note = GroupNote(
        group_id=group_id,
        user_id=current_user.id,
        title=title,
        content=content
    )
    db.session.add(note)
    db.session.commit()
    
    return jsonify({
        'id': note.id,
        'title': note.title,
        'content': note.content,
        'user_name': current_user.name,
        'created_at': note.created_at.isoformat()
    })


@study_groups_bp.route('/<int:group_id>/notes/<int:note_id>/delete', methods=['POST'])
@login_required
def delete_note(group_id, note_id):
    """Delete a shared note"""
    note = GroupNote.query.get_or_404(note_id)
    
    if note.group_id != group_id:
        return jsonify({'error': 'Note not in group'}), 404
    
    if note.user_id != current_user.id:
        return jsonify({'error': 'Not authorized'}), 403
    
    db.session.delete(note)
    db.session.commit()
    
    return jsonify({'status': 'ok'})


# API endpoints for tasks
@study_groups_bp.route('/<int:group_id>/tasks/add', methods=['POST'])
@login_required
def add_task(group_id):
    """Add a shared task to the group"""
    group = StudyGroup.query.get_or_404(group_id)
    
    # Check membership
    membership = GroupMember.query.filter_by(
        group_id=group_id,
        user_id=current_user.id
    ).first()
    
    if not membership:
        return jsonify({'error': 'Not a member'}), 403
    
    title = request.form.get('title')
    description = request.form.get('description')
    assigned_to = request.form.get('assigned_to')
    
    if not title:
        return jsonify({'error': 'Title is required'}), 400
    
    task = GroupTask(
        group_id=group_id,
        user_id=current_user.id,
        title=title,
        description=description,
        assigned_to=int(assigned_to) if assigned_to else None
    )
    db.session.add(task)
    db.session.commit()
    
    return jsonify({
        'id': task.id,
        'title': task.title,
        'description': task.description,
        'status': task.status,
        'user_name': current_user.name,
        'created_at': task.created_at.isoformat()
    })


@study_groups_bp.route('/<int:group_id>/tasks/<int:task_id>/toggle', methods=['POST'])
@login_required
def toggle_task(group_id, task_id):
    """Toggle task completion"""
    task = GroupTask.query.get_or_404(task_id)
    
    if task.group_id != group_id:
        return jsonify({'error': 'Task not in group'}), 404
    
    # Check membership
    membership = GroupMember.query.filter_by(
        group_id=group_id,
        user_id=current_user.id
    ).first()
    
    if not membership:
        return jsonify({'error': 'Not a member'}), 403
    
    if task.status == 'completed':
        task.status = 'pending'
    else:
        task.status = 'completed'
    
    db.session.commit()
    
    return jsonify({'status': task.status})


@study_groups_bp.route('/<int:group_id>/tasks/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task(group_id, task_id):
    """Delete a shared task"""
    task = GroupTask.query.get_or_404(task_id)
    
    if task.group_id != group_id:
        return jsonify({'error': 'Task not in group'}), 404
    
    if task.user_id != current_user.id:
        return jsonify({'error': 'Not authorized'}), 403
    
    db.session.delete(task)
    db.session.commit()
    
    return jsonify({'status': 'ok'})


# API endpoint for messages
@study_groups_bp.route('/<int:group_id>/messages')
@login_required
def get_messages(group_id):
    """Get group messages"""
    # Check membership
    membership = GroupMember.query.filter_by(
        group_id=group_id,
        user_id=current_user.id
    ).first()
    
    if not membership:
        return jsonify({'error': 'Not a member'}), 403
    
    messages = GroupMessage.query.filter_by(group_id=group_id).order_by(
        GroupMessage.created_at.asc()
    ).all()
    
    return jsonify([{
        'id': m.id,
        'user_id': m.user_id,
        'user_name': m.user.name,
        'message': m.message,
        'timestamp': m.created_at.isoformat()
    } for m in messages])
