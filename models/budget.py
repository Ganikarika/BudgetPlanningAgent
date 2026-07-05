from utils.db import db

class Budget(db.Model):
    __tablename__ = 'budget'
    
    budget_id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False, unique=True)
    monthly_income = db.Column(db.Numeric(15, 2), nullable=False, default=0.00)
    fixed_expenses = db.Column(db.Numeric(15, 2), nullable=False, default=0.00)
    recommended_budget = db.Column(db.Numeric(15, 2), nullable=False, default=0.00)
    remaining_amount = db.Column(db.Numeric(15, 2), nullable=False, default=0.00)
    
    # Custom budget distribution percentages (Default: 50% Needs, 30% Wants, 20% Savings)
    needs_percentage = db.Column(db.Integer, nullable=False, default=50)
    wants_percentage = db.Column(db.Integer, nullable=False, default=30)
    savings_percentage = db.Column(db.Integer, nullable=False, default=20)

    def __repr__(self):
        return f"<Budget monthly_income={self.monthly_income} user_id={self.user_id}>"
