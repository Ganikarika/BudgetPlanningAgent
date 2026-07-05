import os
from flask import Blueprint, render_template, redirect, url_for, session, jsonify, flash, current_app
from utils.db import db
from models.user import User
from models.income import Income
from models.expense import Expense
from models.budget import Budget
from models.saving import Saving
from utils.helpers import login_required, get_logged_in_user
from services.analysis import get_monthly_summary
from services.recommendation import generate_local_recommendations
from utils.ai_advisor import get_ai_financial_advice
from utils.chart import (
    get_expense_by_category_data,
    get_monthly_spending_data,
    get_income_vs_expense_data,
    get_savings_progress_data,
    get_budget_distribution_data
)
from datetime import datetime

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
def root():
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))
    return render_template('index.html')

@dashboard_bp.route('/dashboard')
@login_required
def index():
    user = get_logged_in_user()
    
    # Ensure budget model exists
    budget = Budget.query.filter_by(user_id=user.user_id).first()
    if not budget:
        budget = Budget(user_id=user.user_id)
        db.session.add(budget)
        db.session.commit()
        
    # Get current month aggregates using Pandas service
    summary = get_monthly_summary(user.user_id)
    
    # Calculate Savings Goal card (Target sum of all active goals)
    goals = Saving.query.filter_by(user_id=user.user_id).all()
    total_savings_goal = sum(float(g.target_amount) for g in goals)
    
    # Get local recommendations & financial score
    local_rec = generate_local_recommendations(user.user_id)
    financial_score = local_rec['financial_health_score']
    
    # Load or generate AI advice from session to speed up rendering
    ai_suggestions = session.get('ai_advice')
    if not ai_suggestions:
        # Load rule-based suggestions as standard default
        ai_suggestions = local_rec['motivational_advice'] + "\n\n" + "\n".join(local_rec['risk_alerts'])
        
    # Fetch recent transactions (Combine top 3 incomes and top 3 expenses of all time/recent)
    incomes = Income.query.filter_by(user_id=user.user_id).order_by(Income.date.desc()).limit(5).all()
    expenses = Expense.query.filter_by(user_id=user.user_id).order_by(Expense.date.desc()).limit(5).all()
    
    recent_transactions = []
    for inc in incomes:
        recent_transactions.append({
            'type': 'Income',
            'category': 'Income',
            'amount': float(inc.amount),
            'source_desc': inc.source,
            'date': inc.date
        })
    for exp in expenses:
        recent_transactions.append({
            'type': 'Expense',
            'category': exp.category,
            'amount': float(exp.amount),
            'source_desc': exp.description or 'No details',
            'date': exp.date
        })
        
    # Sort merged transactions by date desc
    recent_transactions = sorted(recent_transactions, key=lambda x: x['date'], reverse=True)[:5]
    
    # Check if user has uploaded a profile photo
    profile_photo_exists = os.path.exists(os.path.join(current_app.config['UPLOAD_FOLDER'], f"profile_{user.user_id}.png"))
    
    return render_template(
        'dashboard.html',
        user=user,
        budget=budget,
        summary=summary,
        total_savings_goal=total_savings_goal,
        financial_score=financial_score,
        ai_suggestions=ai_suggestions,
        recent_transactions=recent_transactions,
        profile_photo_exists=profile_photo_exists,
        local_rec=local_rec
    )

@dashboard_bp.route('/dashboard/refresh-ai')
@login_required
def refresh_ai():
    user = get_logged_in_user()
    budget = Budget.query.filter_by(user_id=user.user_id).first()
    income_val = float(budget.monthly_income) if budget else 0.0
    fixed_val = 0.0 # Standard fallback or we can aggregate
    
    # Aggregate current month expenses by category for OpenAI prompt
    today = datetime.today()
    start_of_month = datetime(today.year, today.month, 1).date()
    expenses = Expense.query.filter(Expense.user_id == user.user_id, Expense.date >= start_of_month).all()
    
    expenses_by_cat = {}
    for e in expenses:
        expenses_by_cat[e.category] = expenses_by_cat.get(e.category, 0.0) + float(e.amount)
        if e.category in {'Rent', 'Bills', 'Healthcare'}:
            fixed_val += float(e.amount)
            
    # Get active goals target
    goals = Saving.query.filter_by(user_id=user.user_id).all()
    savings_goal_val = sum(float(g.target_amount) for g in goals)
    
    # Fetch from OpenAI / fallback
    ai_response = get_ai_financial_advice(
        monthly_income=income_val,
        expenses_by_category=expenses_by_cat,
        savings_goal=savings_goal_val,
        fixed_expenses=fixed_val
    )
    
    # Cache in session
    session['ai_advice'] = ai_response
    flash("AI Financial Advisor advice updated successfully!", "success")
    return redirect(url_for('dashboard.index'))

# ==================== CHART DATA API ENDPOINTS ====================

@dashboard_bp.route('/api/chart/expense-by-category')
@login_required
def api_expense_by_category():
    data = get_expense_by_category_data(session['user_id'])
    return jsonify(data)

@dashboard_bp.route('/api/chart/monthly-spending')
@login_required
def api_monthly_spending():
    data = get_monthly_spending_data(session['user_id'])
    return jsonify(data)

@dashboard_bp.route('/api/chart/income-vs-expense')
@login_required
def api_income_vs_expense():
    data = get_income_vs_expense_data(session['user_id'])
    return jsonify(data)

@dashboard_bp.route('/api/chart/savings-progress')
@login_required
def api_savings_progress():
    data = get_savings_progress_data(session['user_id'])
    return jsonify(data)

@dashboard_bp.route('/api/chart/budget-distribution')
@login_required
def api_budget_distribution():
    data = get_budget_distribution_data(session['user_id'])
    return jsonify(data)
