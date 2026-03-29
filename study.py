from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import current_user, login_required
from app import db
from app.models import StudyPlan, Task
from datetime import datetime
import json

study_bp = Blueprint('study', __name__, url_prefix='/study', template_folder='../templates')

@study_bp.route('/')
@login_required
def plans():
    """View study plans"""
    active_plans = StudyPlan.query.filter_by(user_id=current_user.id, is_active=True).all()
    completed_plans = StudyPlan.query.filter_by(user_id=current_user.id, is_active=False).all()
    
    return render_template('study/plans.html', active_plans=active_plans, completed_plans=completed_plans)

@study_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_plan():
    """Create a new study plan"""
    if request.method == 'POST':
        try:
            plan = StudyPlan(
                user_id=current_user.id,
                title=request.form.get('title'),
                subject=request.form.get('subject'),
                description=request.form.get('description'),
                difficulty_level=request.form.get('difficulty_level', 'medium'),
                daily_available_hours=float(request.form.get('daily_available_hours', 4))
            )
            
            # Parse deadline
            deadline_str = request.form.get('deadline')
            if deadline_str:
                plan.deadline = datetime.fromisoformat(deadline_str)
            
            # Generate schedule
            plan.generate_study_schedule()
            
            db.session.add(plan)
            db.session.commit()
            
            flash('Study plan created successfully!', 'success')
            return redirect(url_for('study.view_plan', plan_id=plan.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error creating plan: {str(e)}', 'error')
            return redirect(url_for('study.create_plan'))
    
    return render_template('study/create.html')

@study_bp.route('/plan/<int:plan_id>')
@login_required
def view_plan(plan_id):
    """View a study plan"""
    plan = StudyPlan.query.get_or_404(plan_id)
    
    if plan.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('study.plans'))
    
    schedule = json.loads(plan.schedule) if plan.schedule else {}
    
    return render_template('study/view.html', plan=plan, schedule=schedule)

@study_bp.route('/plan/<int:plan_id>/convert', methods=['POST'])
@login_required
def convert_to_tasks(plan_id):
    """Convert study plan to tasks"""
    plan = StudyPlan.query.get_or_404(plan_id)
    
    if plan.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        schedule = json.loads(plan.schedule) if plan.schedule else {}
        
        for date_str, day_plan in schedule.items():
            # Create a task for each day
            task = Task(
                user_id=current_user.id,
                title=f"{plan.subject} - Study Session",
                description=f"Study session for {plan.subject}. Topics: {', '.join(day_plan.get('topics', []))}",
                deadline=datetime.fromisoformat(f"{date_str}T23:59:59"),
                difficulty=plan.difficulty_level,
                estimated_hours=plan.daily_available_hours,
                category=f"Study: {plan.subject}"
            )
            task.update_priority_auto()
            db.session.add(task)
        
        db.session.commit()
        
        flash('Study plan converted to tasks successfully!', 'success')
        return redirect(url_for('tasks.list_tasks'))
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@study_bp.route('/plan/<int:plan_id>/delete', methods=['POST'])
@login_required
def delete_plan(plan_id):
    """Delete a study plan"""
    plan = StudyPlan.query.get_or_404(plan_id)
    
    if plan.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        db.session.delete(plan)
        db.session.commit()
        flash('Study plan deleted successfully!', 'success')
        return redirect(url_for('study.plans'))
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
