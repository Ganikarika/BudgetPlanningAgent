from flask import Blueprint, render_template, redirect, url_for, request, flash, session
from utils.db import db
from models.income import Income
from utils.helpers import login_required, parse_date
from datetime import datetime, date

income_bp = Blueprint('income', __name__)

@income_bp.route('/')
@login_required
def index():
    user_id = session['user_id']
    incomes = Income.query.filter_by(user_id=user_id).order_by(Income.date.desc()).all()
    total_income = sum(float(i.amount) for i in incomes)
    return render_template('income.html', incomes=incomes, total_income=total_income, date_today=date.today().isoformat())

@income_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        amount = request.form.get('amount', '').strip()
        source = request.form.get('source', '').strip()
        date_str = request.form.get('date', '').strip()
        
        if not amount or not source:
            flash("Amount and Source are required fields.", "danger")
            return redirect(url_for('income.index'))
            
        try:
            amount_val = float(amount)
            if amount_val <= 0:
                flash("Amount must be a positive number.", "danger")
                return redirect(url_for('income.index'))
        except ValueError:
            flash("Invalid amount entered.", "danger")
            return redirect(url_for('income.index'))
            
        new_income = Income(
            user_id=session['user_id'],
            amount=amount_val,
            source=source,
            date=parse_date(date_str)
        )
        
        db.session.add(new_income)
        db.session.commit()
        
        # Clear cached AI advice in session so advisor recalculates
        session.pop('ai_advice', None)
        
        flash("Income record added successfully!", "success")
        return redirect(url_for('income.index'))
        
    return redirect(url_for('income.index'))

@income_bp.route('/edit/<int:income_id>', methods=['GET', 'POST'])
@login_required
def edit(income_id):
    income = Income.query.get_or_404(income_id)
    
    # Secure check
    if income.user_id != session['user_id']:
        flash("Unauthorized action.", "danger")
        return redirect(url_for('income.index'))
        
    if request.method == 'POST':
        amount = request.form.get('amount', '').strip()
        source = request.form.get('source', '').strip()
        date_str = request.form.get('date', '').strip()
        
        if not amount or not source:
            flash("Amount and Source are required fields.", "danger")
            return redirect(url_for('income.index'))
            
        try:
            amount_val = float(amount)
            if amount_val <= 0:
                flash("Amount must be a positive number.", "danger")
                return redirect(url_for('income.index'))
        except ValueError:
            flash("Invalid amount entered.", "danger")
            return redirect(url_for('income.index'))
            
        income.amount = amount_val
        income.source = source
        income.date = parse_date(date_str)
        
        db.session.commit()
        session.pop('ai_advice', None)
        flash("Income record updated successfully!", "success")
        return redirect(url_for('income.index'))
        
    return render_template('edit_income.html', income=income)

@income_bp.route('/delete/<int:income_id>', methods=['POST'])
@login_required
def delete(income_id):
    income = Income.query.get_or_404(income_id)
    
    # Secure check
    if income.user_id != session['user_id']:
        flash("Unauthorized action.", "danger")
        return redirect(url_for('income.index'))
        
    db.session.delete(income)
    db.session.commit()
    session.pop('ai_advice', None)
    flash("Income record deleted successfully.", "success")
    return redirect(url_for('income.index'))
