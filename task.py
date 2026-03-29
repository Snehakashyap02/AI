from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import current_user, login_required
from app import db
from app.models import Task
from datetime import datetime

task_bp = Blueprint('tasks', __name__, url_prefix='/tasks', template_folder='../templates')

@task_bp.route('/')
@login_required
def list_tasks():
    """List all tasks with filtering and sorting"""
    # Get filter parameters
    status = request.args.get('status', 'all')
    priority = request.args.get('priority', 'all')
    sort_by = request.args.get('sort', 'deadline')
    
    # Build query
    query = Task.query.filter_by(user_id=current_user.id)
    
    if status != 'all':
        query = query.filter_by(status=status)
    
    if priority != 'all':
        query = query.filter_by(priority=priority)
    
    # Apply sorting
    if sort_by == 'deadline':
        query = query.order_by(Task.deadline)
    elif sort_by == 'priority':
        priority_order = {'urgent': 4, 'high': 3, 'medium': 2, 'low': 1}
        query = query.order_by(Task.priority)
    elif sort_by == 'created':
        query = query.order_by(Task.created_at.desc())
    
    tasks = query.all()
    
    return render_template('tasks/list.html',
                          tasks=tasks,
                          current_status=status,
                          current_priority=priority,
                          current_sort=sort_by)

@task_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_task():
    """Add a new task"""
    if request.method == 'POST':
        try:
            task = Task(
                user_id=current_user.id,
                title=request.form.get('title'),
                description=request.form.get('description'),
                difficulty=request.form.get('difficulty', 'medium'),
                priority=request.form.get('priority', 'medium'),
                estimated_hours=float(request.form.get('estimated_hours', 0)),
                category=request.form.get('category'),
                tags=request.form.get('tags')
            )
            
            # Parse deadline if provided
            deadline_str = request.form.get('deadline')
            if deadline_str:
                task.deadline = datetime.fromisoformat(deadline_str)
            
            # Auto-update priority based on AI calculation
            task.update_priority_auto()
            
            db.session.add(task)
            db.session.commit()
            
            flash('Task created successfully!', 'success')
            return redirect(url_for('tasks.list_tasks'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating task: {str(e)}', 'error')
            return redirect(url_for('tasks.add_task'))
    
    return render_template('tasks/add.html')

@task_bp.route('/<int:task_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_task(task_id):
    """Edit a task"""
    task = Task.query.get_or_404(task_id)
    
    # Check ownership
    if task.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('tasks.list_tasks'))
    
    if request.method == 'POST':
        try:
            task.title = request.form.get('title', task.title)
            task.description = request.form.get('description', task.description)
            task.difficulty = request.form.get('difficulty', task.difficulty)
            # Only auto-update priority if user didn't explicitly set it
            user_priority = request.form.get('priority')
            if user_priority:
                task.priority = user_priority
            task.estimated_hours = float(request.form.get('estimated_hours', task.estimated_hours or 0))
            task.category = request.form.get('category', task.category)
            task.tags = request.form.get('tags', task.tags)
            task.status = request.form.get('status', task.status)
            
            # Update deadline
            deadline_str = request.form.get('deadline')
            if deadline_str:
                task.deadline = datetime.fromisoformat(deadline_str)
            
            # Only auto-update priority if user didn't explicitly set it and status changed
            # Don't auto-update when manually changing priority
            # task.update_priority_auto() - disabled auto update
            
            db.session.commit()
            flash('Task updated successfully!', 'success')
            return redirect(url_for('tasks.list_tasks'))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating task: {str(e)}', 'error')
    
    return render_template('tasks/edit.html', task=task)

@task_bp.route('/<int:task_id>/delete', methods=['POST'])
@login_required
def delete_task(task_id):
    """Delete a task"""
    task = Task.query.get_or_404(task_id)
    
    if task.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('tasks.list_tasks'))
    
    try:
        db.session.delete(task)
        db.session.commit()
        flash('Task deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting task: {str(e)}', 'error')
    
    return redirect(url_for('tasks.list_tasks'))

@task_bp.route('/<int:task_id>/toggle', methods=['POST'])
@login_required
def toggle_task(task_id):
    """Toggle task completion status"""
    task = Task.query.get_or_404(task_id)
    
    if task.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('tasks.list_tasks'))
    
    try:
        if task.status == 'completed':
            task.status = 'pending'
            task.completed_at = None
            flash('Task marked as pending', 'success')
        else:
            task.status = 'completed'
            task.completed_at = datetime.utcnow()
            flash('Task completed!', 'success')
        
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        flash(f'Error updating task: {str(e)}', 'error')
    
    return redirect(url_for('tasks.list_tasks'))

@task_bp.route('/delete-completed', methods=['POST'])
@login_required
def delete_completed_tasks():
    """Delete all completed tasks for the current user"""
    try:
        deleted_count = Task.query.filter_by(
            user_id=current_user.id, 
            status='completed'
        ).delete()
        db.session.commit()
        flash(f'{deleted_count} completed task(s) deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting tasks: {str(e)}', 'error')
    
    return redirect(url_for('tasks.list_tasks'))

@task_bp.route('/complete-all', methods=['POST'])
@login_required
def complete_all_tasks():
    """Mark all pending tasks as completed"""
    try:
        updated_count = Task.query.filter_by(
            user_id=current_user.id, 
            status='pending'
        ).update({'status': 'completed', 'completed_at': datetime.utcnow()})
        db.session.commit()
        flash(f'{updated_count} task(s) marked as completed!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error completing tasks: {str(e)}', 'error')
    
    return redirect(url_for('tasks.list_tasks'))

@task_bp.route('/delete-all', methods=['POST'])
@login_required
def delete_all_tasks():
    """Delete ALL tasks for the current user"""
    try:
        deleted_count = Task.query.filter_by(user_id=current_user.id).delete()
        db.session.commit()
        flash(f'{deleted_count} task(s) deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting tasks: {str(e)}', 'error')
    
    return redirect(url_for('tasks.list_tasks'))
