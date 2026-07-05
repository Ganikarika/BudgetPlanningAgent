from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from utils.db import db
from models.saving import Saving
from utils.helpers import login_required, parse_date
from datetime import datetime

savings_bp = Blueprint('savings', __name__)

@savings_bp.route('/')
@login_required
def index():
    user_id = session['user_id']
    goals = Saving.query.filter_by(user_id=user_id).all()
    return render_template('savings.html', goals=goals)

@savings_bp.route('/add', methods=['POST'])
@login_required
def add():
    goal = request.form.get('goal', '').strip()
    target_amount = request.form.get('target_amount', '').strip()
    current_amount = request.form.get('current_amount', '0').strip()
    deadline_str = request.form.get('deadline', '').strip()
    
    if not goal or not target_amount or not deadline_str:
        flash("Goal name, Target amount, and Deadline are required.", "danger")
        return redirect(url_for('savings.index'))
        
    try:
        target_val = float(target_amount)
        current_val = float(current_amount)
        if target_val <= 0 or current_val < 0:
            flash("Amounts must be positive numbers.", "danger")
            return redirect(url_for('savings.index'))
    except ValueError:
        flash("Invalid numerical values entered.", "danger")
        return redirect(url_for('savings.index'))
        
    new_goal = Saving(
        user_id=session['user_id'],
        goal=goal,
        target_amount=target_val,
        current_amount=current_val,
        deadline=parse_date(deadline_str)
    )
    
    db.session.add(new_goal)
    db.session.commit()
    
    session.pop('ai_advice', None)
    flash("Savings goal created successfully!", "success")
    return redirect(url_for('savings.index'))

@savings_bp.route('/edit/<int:saving_id>', methods=['POST'])
@login_required
def edit(saving_id):
    saving = Saving.query.get_or_404(saving_id)
    
    # Secure check
    if saving.user_id != session['user_id']:
        flash("Unauthorized action.", "danger")
        return redirect(url_for('savings.index'))
        
    goal = request.form.get('goal', '').strip()
    target_amount = request.form.get('target_amount', '').strip()
    current_amount = request.form.get('current_amount', '').strip()
    deadline_str = request.form.get('deadline', '').strip()
    
    if not goal or not target_amount or not current_amount or not deadline_str:
        flash("All fields are required to update the savings goal.", "danger")
        return redirect(url_for('savings.index'))
        
    try:
        target_val = float(target_amount)
        current_val = float(current_amount)
        if target_val <= 0 or current_val < 0:
            flash("Amounts must be positive numbers.", "danger")
            return redirect(url_for('savings.index'))
    except ValueError:
        flash("Invalid numerical values entered.", "danger")
        return redirect(url_for('savings.index'))
        
    saving.goal = goal
    saving.target_amount = target_val
    saving.current_amount = current_val
    saving.deadline = parse_date(deadline_str)
    
    db.session.commit()
    session.pop('ai_advice', None)
    flash("Savings goal updated successfully!", "success")
    return redirect(url_for('savings.index'))

@savings_bp.route('/delete/<int:saving_id>', methods=['POST'])
@login_required
def delete(saving_id):
    saving = Saving.query.get_or_404(saving_id)
    
    # Secure check
    if saving.user_id != session['user_id']:
        flash("Unauthorized action.", "danger")
        return redirect(url_for('savings.index'))
        
    db.session.delete(saving)
    db.session.commit()
    session.pop('ai_advice', None)
    flash("Savings goal deleted successfully.", "success")
    return redirect(url_for('savings.index'))
