import pandas as pd
from models.expense import Expense
from models.income import Income
from models.budget import Budget
from utils.db import db
from datetime import datetime, date

def get_user_dataframes(user_id):
    """
    Queries user's income and expenses, returning them as Pandas DataFrames.
    Returns (income_df, expense_df).
    """
    # Fetch income
    incomes = Income.query.filter_by(user_id=user_id).all()
    income_data = [{
        'amount': float(i.amount),
        'source': i.source,
        'date': i.date
    } for i in incomes]
    income_df = pd.DataFrame(income_data)
    if income_df.empty:
        income_df = pd.DataFrame(columns=['amount', 'source', 'date'])
    else:
        income_df['date'] = pd.to_datetime(income_df['date'])

    # Fetch expenses
    expenses = Expense.query.filter_by(user_id=user_id).all()
    expense_data = [{
        'amount': float(e.amount),
        'category': e.category,
        'description': e.description,
        'date': e.date
    } for e in expenses]
    expense_df = pd.DataFrame(expense_data)
    if expense_df.empty:
        expense_df = pd.DataFrame(columns=['amount', 'category', 'description', 'date'])
    else:
        expense_df['date'] = pd.to_datetime(expense_df['date'])

    return income_df, expense_df

def get_monthly_summary(user_id):
    """
    Calculates monthly statistics including total income, total expenses,
    remaining budget (savings), and average spending per transaction using Pandas.
    """
    income_df, expense_df = get_user_dataframes(user_id)
    
    # Filter for current month
    today = datetime.today()
    start_of_month = pd.Timestamp(today.year, today.month, 1)
    
    # Calculate current month's aggregates
    curr_income = 0.0
    if not income_df.empty:
        curr_month_income_df = income_df[income_df['date'] >= start_of_month]
        curr_income = float(curr_month_income_df['amount'].sum())
        
    curr_expense = 0.0
    avg_expense_item = 0.0
    if not expense_df.empty:
        curr_month_expense_df = expense_df[expense_df['date'] >= start_of_month]
        curr_expense = float(curr_month_expense_df['amount'].sum())
        if not curr_month_expense_df.empty:
            avg_expense_item = float(curr_month_expense_df['amount'].mean())

    remaining = curr_income - curr_expense
    savings_pct = (remaining / curr_income * 100) if curr_income > 0 else 0.0

    return {
        'current_month_income': curr_income,
        'current_month_expenses': curr_expense,
        'remaining_budget': remaining,
        'savings_percentage': round(savings_pct, 1),
        'average_transaction_spend': round(avg_expense_item, 2)
    }

def get_category_wise_analysis(user_id):
    """
    Groups expenses by category, calculates totals, percentages of total expenses,
    and returns a ranked list from highest spending to lowest.
    """
    _, expense_df = get_user_dataframes(user_id)
    
    if expense_df.empty:
        return []
        
    # Group by category
    group = expense_df.groupby('category')['amount'].sum().reset_index()
    total_spend = group['amount'].sum()
    
    if total_spend > 0:
        group['percentage'] = (group['amount'] / total_spend) * 100
    else:
        group['percentage'] = 0.0
        
    # Rank descending
    group = group.sort_values(by='amount', ascending=False)
    
    analysis = []
    for _, row in group.iterrows():
        analysis.append({
            'category': row['category'],
            'total': float(row['amount']),
            'percentage': round(float(row['percentage']), 1)
        })
        
    return analysis

def get_financial_highlights(user_id):
    """
    Extracts high/low metrics:
    - Highest expense item
    - Lowest expense item
    - Historical savings growth (accumulative remaining savings over months)
    """
    income_df, expense_df = get_user_dataframes(user_id)
    
    highlights = {
        'highest_expense': {'amount': 0.0, 'category': 'None', 'description': 'No transactions'},
        'lowest_expense': {'amount': 0.0, 'category': 'None', 'description': 'No transactions'},
        'savings_growth': []
    }
    
    # High and Low
    if not expense_df.empty:
        highest_idx = expense_df['amount'].idxmax()
        lowest_idx = expense_df['amount'].idxmin()
        
        high_row = expense_df.loc[highest_idx]
        low_row = expense_df.loc[lowest_idx]
        
        highlights['highest_expense'] = {
            'amount': float(high_row['amount']),
            'category': high_row['category'],
            'description': high_row['description'] or 'No description'
        }
        highlights['lowest_expense'] = {
            'amount': float(low_row['amount']),
            'category': low_row['category'],
            'description': low_row['description'] or 'No description'
        }
        
    # Savings growth analysis month-by-month
    if not income_df.empty or not expense_df.empty:
        # Create continuous timeline of months
        # Merge income and expenses
        inc_df = income_df.copy()
        inc_df['type'] = 'income'
        exp_df = expense_df.copy()
        exp_df['type'] = 'expense'
        
        combined = pd.concat([inc_df, exp_df], ignore_index=True)
        if not combined.empty:
            combined['month_year'] = combined['date'].dt.strftime('%Y-%m')
            
            # Pivot to calculate net savings per month
            pivot = combined.pivot_table(index='month_year', columns='type', values='amount', aggfunc='sum').fillna(0.0)
            if 'income' not in pivot.columns:
                pivot['income'] = 0.0
            if 'expense' not in pivot.columns:
                pivot['expense'] = 0.0
                
            pivot['net_savings'] = pivot['income'] - pivot['expense']
            pivot['cumulative_savings'] = pivot['net_savings'].cumsum()
            
            # Sort by date
            pivot = pivot.sort_index()
            
            for m_y, row in pivot.iterrows():
                # Convert YYYY-MM to readable name e.g. Feb 2026
                dt_obj = datetime.strptime(m_y, "%Y-%m")
                highlights['savings_growth'].append({
                    'month': dt_obj.strftime('%b %Y'),
                    'net': float(row['net_savings']),
                    'cumulative': float(row['cumulative_savings'])
                })
                
    return highlights
