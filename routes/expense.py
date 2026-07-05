from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from utils.db import db
from models.expense import Expense
from utils.helpers import login_required, parse_date
from datetime import datetime, date

expense_bp = Blueprint('expense', __name__)

CATEGORIES = ['Food', 'Rent', 'Shopping', 'Travel', 'Bills', 'Healthcare', 'Entertainment', 'Education', 'Other']

@expense_bp.route('/')
@login_required
def index():
    user_id = session['user_id']
    
    # Query parameters for filtering, searching and pagination
    category_filter = request.args.get('category', '').strip()
    search_query = request.args.get('search', '').strip()
    start_date_str = request.args.get('start_date', '').strip()
    end_date_str = request.args.get('end_date', '').strip()
    
    page = request.args.get('page', 1, type=int)
    per_page = 10
    
    # Start base query
    query = Expense.query.filter_by(user_id=user_id)
    
    # Apply category filter
    if category_filter and category_filter in CATEGORIES:
        query = query.filter(Expense.category == category_filter)
        
    # Apply search text filter
    if search_query:
        query = query.filter(Expense.description.like(f"%{search_query}%"))
        
    # Apply date filters
    if start_date_str:
        try:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            query = query.filter(Expense.date >= start_date)
        except ValueError:
            pass
            
    if end_date_str:
        try:
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
            query = query.filter(Expense.date <= end_date)
        except ValueError:
            pass
            
    # Order by date descending
    query = query.order_by(Expense.date.desc())
    
    # Paginate results
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    expenses = pagination.items
    
    # Calculate sum of all matching expenses
    total_matching_expense = sum(float(e.amount) for e in query.all())
    
    return render_template(
        'expenses.html',
        expenses=expenses,
        pagination=pagination,
        categories=CATEGORIES,
        selected_category=category_filter,
        search_query=search_query,
        start_date=start_date_str,
        end_date=end_date_str,
        total_matching_expense=total_matching_expense,
        date_today=date.today().isoformat()
    )

@expense_bp.route('/add', methods=['POST'])
@login_required
def add():
    amount = request.form.get('amount', '').strip()
    category = request.form.get('category', '').strip()
    description = request.form.get('description', '').strip()
    date_str = request.form.get('date', '').strip()
    
    if not amount or not category:
        flash("Amount and Category are required.", "danger")
        return redirect(url_for('expense.index'))
        
    if category not in CATEGORIES:
        flash("Invalid expense category.", "danger")
        return redirect(url_for('expense.index'))
        
    try:
        amount_val = float(amount)
        if amount_val <= 0:
            flash("Amount must be a positive number.", "danger")
            return redirect(url_for('expense.index'))
    except ValueError:
        flash("Invalid amount entered.", "danger")
        return redirect(url_for('expense.index'))
        
    new_expense = Expense(
        user_id=session['user_id'],
        amount=amount_val,
        category=category,
        description=description,
        date=parse_date(date_str)
    )
    
    db.session.add(new_expense)
    db.session.commit()
    
    # Invalidate AI Cache
    session.pop('ai_advice', None)
    
    flash("Expense record added successfully!", "success")
    return redirect(url_for('expense.index'))

@expense_bp.route('/edit/<int:expense_id>', methods=['GET', 'POST'])
@login_required
def edit(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    
    # Secure check
    if expense.user_id != session['user_id']:
        flash("Unauthorized action.", "danger")
        return redirect(url_for('expense.index'))
        
    if request.method == 'POST':
        amount = request.form.get('amount', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        date_str = request.form.get('date', '').strip()
        
        if not amount or not category:
            flash("Amount and Category are required.", "danger")
            return redirect(url_for('expense.index'))
            
        if category not in CATEGORIES:
            flash("Invalid expense category.", "danger")
            return redirect(url_for('expense.index'))
            
        try:
            amount_val = float(amount)
            if amount_val <= 0:
                flash("Amount must be a positive number.", "danger")
                return redirect(url_for('expense.index'))
        except ValueError:
            flash("Invalid amount entered.", "danger")
            return redirect(url_for('expense.index'))
            
        expense.amount = amount_val
        expense.category = category
        expense.description = description
        expense.date = parse_date(date_str)
        
        db.session.commit()
        session.pop('ai_advice', None)
        flash("Expense record updated successfully!", "success")
        return redirect(url_for('expense.index'))
        
    return render_template('edit_expense.html', expense=expense, categories=CATEGORIES)

@expense_bp.route('/delete/<int:expense_id>', methods=['POST'])
@login_required
def delete(expense_id):
    expense = Expense.query.get_or_404(expense_id)
    
    # Secure check
    if expense.user_id != session['user_id']:
        flash("Unauthorized action.", "danger")
        return redirect(url_for('expense.index'))
        
    db.session.delete(expense)
    db.session.commit()
    session.pop('ai_advice', None)
    flash("Expense record deleted successfully.", "success")
    return redirect(url_for('expense.index'))
