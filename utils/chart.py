from sqlalchemy import func
from datetime import datetime, timedelta
from models.expense import Expense
from models.income import Income
from models.saving import Saving
from models.budget import Budget
from utils.db import db
import pandas as pd

def get_expense_by_category_data(user_id):
    """Compiles total expenses grouped by category for the user."""
    results = db.session.query(
        Expense.category,
        func.sum(Expense.amount).label('total')
    ).filter(Expense.user_id == user_id).group_by(Expense.category).all()
    
    labels = [r[0] for r in results]
    data = [float(r[1]) for r in results]
    
    # If no data, return placeholder to keep chart rendering nicely
    if not labels:
        labels = ["No Expenses"]
        data = [0.0]
        
    return {"labels": labels, "data": data}

def get_monthly_spending_data(user_id):
    """Compiles monthly expense totals for the past 6 months."""
    six_months_ago = datetime.today() - timedelta(days=180)
    results = db.session.query(
        Expense.date,
        Expense.amount
    ).filter(
        Expense.user_id == user_id,
        Expense.date >= six_months_ago
    ).order_by(Expense.date).all()
    
    if not results:
        return {"labels": [datetime.today().strftime('%b %Y')], "data": [0.0]}
        
    # Process using Pandas
    df = pd.DataFrame([(r[0], float(r[1])) for r in results], columns=['date', 'amount'])
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.strftime('%b %Y')
    
    monthly_grouped = df.groupby('month')['amount'].sum().reset_index()
    # Sort months by date order
    monthly_grouped['date_obj'] = pd.to_datetime(monthly_grouped['month'], format='%b %Y')
    monthly_grouped = monthly_grouped.sort_values('date_obj')
    
    return {
        "labels": monthly_grouped['month'].tolist(),
        "data": monthly_grouped['amount'].tolist()
    }

def get_income_vs_expense_data(user_id):
    """Calculates income vs expenses for the current month."""
    today = datetime.today()
    start_of_month = date_obj = datetime(today.year, today.month, 1).date()
    
    total_income = db.session.query(func.sum(Income.amount)).filter(
        Income.user_id == user_id,
        Income.date >= start_of_month
    ).scalar() or 0.0
    
    total_expense = db.session.query(func.sum(Expense.amount)).filter(
        Expense.user_id == user_id,
        Expense.date >= start_of_month
    ).scalar() or 0.0
    
    return {
        "labels": ["Total Income", "Total Expenses"],
        "data": [float(total_income), float(total_expense)]
    }

def get_savings_progress_data(user_id):
    """Gathers data for user savings goal progress bars and target completion levels."""
    goals = Saving.query.filter_by(user_id=user_id).all()
    labels = [g.goal for g in goals]
    target_data = [float(g.target_amount) for g in goals]
    current_data = [float(g.current_amount) for g in goals]
    
    if not goals:
        labels = ["No Active Goals"]
        target_data = [0.0]
        current_data = [0.0]
        
    return {
        "labels": labels,
        "targets": target_data,
        "currents": current_data
    }

def get_budget_distribution_data(user_id):
    """Returns recommended vs actual budgets based on the Needs/Wants/Savings splits."""
    budget = Budget.query.filter_by(user_id=user_id).first()
    
    if not budget or float(budget.monthly_income) == 0:
        return {
            "labels": ["Needs", "Wants", "Savings"],
            "recommended": [0.0, 0.0, 0.0],
            "actual": [0.0, 0.0, 0.0]
        }
        
    income = float(budget.monthly_income)
    
    # Recommended distribution
    rec_needs = income * (budget.needs_percentage / 100.0)
    rec_wants = income * (budget.wants_percentage / 100.0)
    rec_savings = income * (budget.savings_percentage / 100.0)
    
    # Calculate actual spending categories
    today = datetime.today()
    start_of_month = datetime(today.year, today.month, 1).date()
    
    # Fetch current month's expenses
    expenses = Expense.query.filter(
        Expense.user_id == user_id,
        Expense.date >= start_of_month
    ).all()
    
    act_needs = 0.0
    act_wants = 0.0
    
    # Define needs and wants categories
    needs_categories = {'Rent', 'Bills', 'Healthcare', 'Food'}
    
    for e in expenses:
        if e.category in needs_categories:
            act_needs += float(e.amount)
        else:
            act_wants += float(e.amount)
            
    # Actual savings is remaining income
    act_savings = max(0.0, income - (act_needs + act_wants))
    
    return {
        "labels": ["Needs", "Wants", "Savings"],
        "recommended": [rec_needs, rec_wants, rec_savings],
        "actual": [act_needs, act_wants, act_savings]
    }
