def calculate_recommended_budget(monthly_income, needs_pct=50, wants_pct=30, savings_pct=20, fixed_expenses=0.0):
    """
    Calculates recommended budget allocations based on custom percentages.
    Needs default to 50%, Wants to 30%, and Savings to 20%.
    """
    try:
        monthly_income = float(monthly_income)
        fixed_expenses = float(fixed_expenses)
    except (ValueError, TypeError):
        monthly_income = 0.0
        fixed_expenses = 0.0

    needs_budget = monthly_income * (needs_pct / 100.0)
    wants_budget = monthly_income * (wants_pct / 100.0)
    savings_budget = monthly_income * (savings_pct / 100.0)
    
    # Adjust Needs budget if fixed expenses exceed the percentage recommendation
    adjusted_needs = max(needs_budget, fixed_expenses)
    
    category_recommendations = {
        # Needs
        'Rent': fixed_expenses * 0.6 if fixed_expenses > 0 else needs_budget * 0.4,
        'Bills': fixed_expenses * 0.2 if fixed_expenses > 0 else needs_budget * 0.15,
        'Healthcare': fixed_expenses * 0.1 if fixed_expenses > 0 else needs_budget * 0.1,
        'Food': needs_budget * 0.35 if fixed_expenses == 0 else max(0.0, adjusted_needs - (fixed_expenses * 0.9)),
        
        # Wants
        'Shopping': wants_budget * 0.3,
        'Travel': wants_budget * 0.25,
        'Entertainment': wants_budget * 0.25,
        'Education': wants_budget * 0.1,
        'Other': wants_budget * 0.1
    }
    
    return {
        'needs_budget': adjusted_needs,
        'wants_budget': wants_budget,
        'savings_budget': savings_budget,
        'total_recommended': adjusted_needs + wants_budget,
        'remaining_balance': max(0.0, monthly_income - (adjusted_needs + wants_budget + savings_budget)),
        'savings_percentage': (savings_budget / monthly_income * 100) if monthly_income > 0 else 0.0,
        'category_recommendations': category_recommendations
    }
