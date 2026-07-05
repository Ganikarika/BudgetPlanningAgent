from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from utils.db import db
from models.budget import Budget
from models.expense import Expense
from utils.helpers import login_required, get_logged_in_user
from utils.budget_calculator import calculate_recommended_budget
from sqlalchemy import func
from datetime import datetime

budget_bp = Blueprint('budget', __name__)

@budget_bp.route('/')
@login_required
def index():
    user_id = session['user_id']
    
    # Fetch user's budget settings (or create them if not present)
    budget = Budget.query.filter_by(user_id=user_id).first()
    if not budget:
        budget = Budget(user_id=user_id)
        db.session.add(budget)
        db.session.commit()
        
    # Calculate recommended distributions
    rec = calculate_recommended_budget(
        monthly_income=float(budget.monthly_income),
        needs_pct=budget.needs_percentage,
        wants_pct=budget.wants_percentage,
        savings_pct=budget.savings_percentage,
        fixed_expenses=float(budget.fixed_expenses)
    )
    
    # Calculate actual expenses for the current month
    today = datetime.today()
    start_of_month = datetime(today.year, today.month, 1).date()
    
    actual_total_expense = db.session.query(func.sum(Expense.amount)).filter(
        Expense.user_id == user_id,
        Expense.date >= start_of_month
    ).scalar() or 0.00
    
    # Update recommended budget and remaining amount in DB dynamically
    budget.recommended_budget = rec['total_recommended']
    budget.remaining_amount = float(budget.monthly_income) - float(actual_total_expense)
    db.session.commit()
    
    # Calculate actual spending by category group
    # Needs: Rent, Bills, Healthcare, Food
    needs_cats = {'Rent', 'Bills', 'Healthcare', 'Food'}
    actual_needs = db.session.query(func.sum(Expense.amount)).filter(
        Expense.user_id == user_id,
        Expense.date >= start_of_month,
        Expense.category.in_(needs_cats)
    ).scalar() or 0.00
    
    actual_wants = db.session.query(func.sum(Expense.amount)).filter(
        Expense.user_id == user_id,
        Expense.date >= start_of_month,
        ~Expense.category.in_(needs_cats)
    ).scalar() or 0.00
    
    actual_savings = max(0.0, float(budget.monthly_income) - float(actual_total_expense))
    
    return render_template(
        'budget.html',
        budget=budget,
        recommendations=rec,
        actual_needs=float(actual_needs),
        actual_wants=float(actual_wants),
        actual_savings=actual_savings,
        actual_total_expense=float(actual_total_expense)
    )

@budget_bp.route('/update', methods=['POST'])
@login_required
def update():
    user_id = session['user_id']
    budget = Budget.query.filter_by(user_id=user_id).first()
    
    if not budget:
        budget = Budget(user_id=user_id)
        db.session.add(budget)
        
    monthly_income = request.form.get('monthly_income', '0').strip()
    fixed_expenses = request.form.get('fixed_expenses', '0').strip()
    needs_pct = request.form.get('needs_percentage', '50').strip()
    wants_pct = request.form.get('wants_percentage', '30').strip()
    savings_pct = request.form.get('savings_percentage', '20').strip()
    
    try:
        income_val = float(monthly_income)
        fixed_val = float(fixed_expenses)
        n_pct = int(needs_pct)
        w_pct = int(wants_pct)
        s_pct = int(savings_pct)
        
        if income_val < 0 or fixed_val < 0 or n_pct < 0 or w_pct < 0 or s_pct < 0:
            flash("All values must be positive numbers.", "danger")
            return redirect(url_for('budget.index'))
            
        if (n_pct + w_pct + s_pct) != 100:
            flash("Custom percentages (Needs + Wants + Savings) must equal exactly 100%.", "danger")
            return redirect(url_for('budget.index'))
            
    except ValueError:
        flash("Invalid numerical values entered.", "danger")
        return redirect(url_for('budget.index'))
        
    budget.monthly_income = income_val
    budget.fixed_expenses = fixed_val
    budget.needs_percentage = n_pct
    budget.wants_percentage = w_pct
    budget.savings_percentage = s_pct
    
    db.session.commit()
    
    # Invalidate AI Cache in session so new guidelines are factored in
    session.pop('ai_advice', None)
    
    flash("Budget configuration updated successfully!", "success")
    return redirect(url_for('budget.index'))
