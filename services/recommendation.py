from models.budget import Budget
from models.expense import Expense
from models.saving import Saving
from services.analysis import get_monthly_summary, get_category_wise_analysis
from datetime import datetime

def generate_local_recommendations(user_id):
    """
    Assembles offline localized alerts, recommendations, and motivational advice
    for a user based on their current budget setups, expenses, and savings goals.
    """
    budget = Budget.query.filter_by(user_id=user_id).first()
    summary = get_monthly_summary(user_id)
    categories = get_category_wise_analysis(user_id)
    savings_goals = Saving.query.filter_by(user_id=user_id).all()
    
    income = float(budget.monthly_income) if budget else 0.0
    needs_pct = budget.needs_percentage if budget else 50
    wants_pct = budget.wants_percentage if budget else 30
    savings_pct = budget.savings_percentage if budget else 20
    
    total_expenses = summary['current_month_expenses']
    net_savings = summary['remaining_budget']
    
    # Base Financial Health Score
    health_score = 100
    risk_alerts = []
    saving_tips = []
    motivational_advice = ""
    
    # 1. Evaluate Spending vs Income
    if income > 0:
        expense_ratio = (total_expenses / income) * 100
        if expense_ratio > 100:
            health_score -= 50
            risk_alerts.append("🚨 **Critical Alert:** Your current month's expenses exceed your total monthly income! You are accumulated debt.")
        elif expense_ratio > 85:
            health_score -= 30
            risk_alerts.append("⚠️ **High Risk Alert:** You have spent over 85% of your income. Your safety margin is extremely thin.")
        elif expense_ratio > 50:
            health_score -= 10
            risk_alerts.append("ℹ️ **Standard Alert:** You are spending over 50% of your income. Keep an eye on non-essential purchases.")
    else:
        health_score = 50
        risk_alerts.append("⚠️ Please set your monthly income in the **Budget Module** to get custom budget analyses.")
        
    # 2. Evaluate Savings Goals
    active_goals_met = True
    if savings_goals:
        for goal in savings_goals:
            # Check if deadline is approaching and progress is low
            if goal.deadline:
                days_left = (goal.deadline - datetime.today().date()).days
                progress_pct = goal.completion_percentage
                if days_left < 30 and progress_pct < 50:
                    health_score -= 10
                    risk_alerts.append(f"⏰ **Savings Alert:** Goal '{goal.goal}' is due in {days_left} days but is only {progress_pct}% complete.")
                    active_goals_met = False
    else:
        saving_tips.append("💡 **Saving Tip:** Set up a specific Savings Goal (e.g. Emergency Fund) to track target dates and build saving habits.")
        
    # 3. Evaluate Category Allocations (Needs vs Wants splits)
    needs_categories = {'Rent', 'Bills', 'Healthcare', 'Food'}
    actual_needs = 0.0
    actual_wants = 0.0
    
    for c in categories:
        if c['category'] in needs_categories:
            actual_needs += c['total']
        else:
            actual_wants += c['total']
            
    if income > 0:
        actual_needs_pct = (actual_needs / income) * 100
        actual_wants_pct = (actual_wants / income) * 100
        
        if actual_needs_pct > needs_pct:
            health_score -= 15
            risk_alerts.append(f"⚠️ **Needs Alert:** Your Fixed/Needs spending ({actual_needs_pct:.1f}%) exceeds your budget ceiling of {needs_pct}%.")
            saving_tips.append("💡 Try negotiating bills, shopping for lower grocery rates, or reviewing utility consumption to decrease fixed Needs costs.")
            
        if actual_wants_pct > wants_pct:
            health_score -= 15
            risk_alerts.append(f"⚠️ **Wants Alert:** Your luxury/Wants spending ({actual_wants_pct:.1f}%) exceeds your targeted allocation of {wants_pct}%.")
            saving_tips.append("💡 Reduce discretionary shopping and entertainment. Try using the 'cash-only envelope' system for wants.")
            
    # Compile generic saving tips if list is short
    if len(saving_tips) < 2:
        saving_tips.append("💡 Consider setting up automated transfers of 10% of every paycheck directly to a separate savings account.")
        saving_tips.append("💡 Use cash back credit cards or coupon apps for necessary food and household purchases, and save the difference.")

    # 4. Motivational Advice & Financial Health Rating
    health_score = max(5, min(100, health_score))
    
    if health_score >= 85:
        motivational_advice = "🌟 **Exceptional Work!** You are demonstrating superb financial discipline. Keep up the high savings rates and focus on investing your surpluses."
    elif health_score >= 70:
        motivational_advice = "👍 **Good Job!** Your budget is largely balanced, and you are building positive momentum. Make small adjustments in your wants to reach optimal efficiency."
    elif health_score >= 50:
        motivational_advice = "📈 **Room to Grow:** Your spending is stable, but high expenses are holding you back. Focus on eliminating high-interest debt and setting clear savings targets."
    else:
        motivational_advice = "⚠️ **Action Required:** Your financial safety is compromised. Please prioritize establishing a minor emergency fund and reducing all non-essential retail/shopping bills."
        
    return {
        'financial_health_score': health_score,
        'risk_alerts': risk_alerts,
        'saving_tips': saving_tips,
        'motivational_advice': motivational_advice,
        'weekly_recommendation': "Set aside 30 minutes on Sunday to log receipts and review your transaction counts.",
        'monthly_recommendation': f"Aim to trim ₹{((total_expenses * 0.1) if total_expenses > 0 else 2000.0):,.0f} from your variable wants categories next month."
    }
