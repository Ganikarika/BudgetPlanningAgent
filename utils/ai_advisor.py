import os
import logging
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("ai_advisor")


def get_ai_financial_advice(monthly_income, expenses_by_category, savings_goal=0.0, fixed_expenses=0.0):
    """
    Generates AI-powered financial advice using the Groq API.
    Falls back to a rule-based advisor if the API is unavailable.
    """

    api_key = os.getenv("GROQ_API_KEY")

    expenses_text = "\n".join(
        [
            f"- {cat}: ₹{float(amount):,.2f}"
            for cat, amount in expenses_by_category.items()
            if float(amount) > 0
        ]
    )

    if not expenses_text:
        expenses_text = "- No recorded expenses yet."

    total_expenses = sum(float(amount) for amount in expenses_by_category.values())
    net_savings = monthly_income - total_expenses

    prompt = f"""
My monthly income is ₹{monthly_income:,.2f}.

Current Expenses:
{expenses_text}

Savings Goal: ₹{savings_goal:,.2f}
Fixed Expenses: ₹{fixed_expenses:,.2f}

Total Expenses: ₹{total_expenses:,.2f}
Remaining Balance: ₹{net_savings:,.2f}

Analyze my financial situation.

Provide:

1. Financial Health Score (0-100)
2. Overspending Alerts
3. Savings Suggestions
4. Emergency Fund Advice
5. Weekly Recommendations
6. Monthly Recommendations

Format the response using professional Markdown with headings, bullet points and emojis.
"""

    if not api_key:
        logger.warning("GROQ_API_KEY not found. Using offline advisor.")
        return generate_fallback_advice(
            monthly_income,
            total_expenses,
            net_savings,
            expenses_by_category,
            savings_goal,
        )

    try:
        client = Groq(api_key=api_key)

        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert personal financial advisor."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.7,
            max_tokens=1000,
        )

        return response.choices[0].message.content

    except Exception as e:
        logger.error(f"Groq API Error: {e}")

        return (
            "> ⚠️ **AI service is currently unavailable. Displaying offline financial analysis instead.**\n\n"
            + generate_fallback_advice(
                monthly_income,
                total_expenses,
                net_savings,
                expenses_by_category,
                savings_goal,
            )
        )


def generate_fallback_advice(income, total_expenses, net_savings, expenses, savings_goal):

    expense_ratio = (total_expenses / income * 100) if income > 0 else 0
    savings_ratio = (net_savings / income * 100) if income > 0 else 0

    score = 100

    if expense_ratio > 80:
        score -= 40
    elif expense_ratio > 60:
        score -= 20
    else:
        score -= 5

    if net_savings < savings_goal:
        score -= 15

    score = max(10, min(score, 100))

    rent = float(expenses.get("Rent", 0))
    food = float(expenses.get("Food", 0))
    shopping = float(expenses.get("Shopping", 0))

    alerts = []

    if rent > income * 0.40:
        alerts.append(
            "⚠️ Rent exceeds 40% of your income. Consider reducing housing expenses."
        )

    if food > income * 0.25:
        alerts.append(
            "⚠️ Food expenses are higher than recommended."
        )

    if shopping > income * 0.15:
        alerts.append(
            "⚠️ Shopping expenses are high. Avoid unnecessary purchases."
        )

    if expense_ratio > 80:
        alerts.append(
            "🚨 You are spending more than 80% of your monthly income."
        )

    if not alerts:
        alerts.append("✅ Your spending is currently well balanced.")

    emergency_fund = max(50000, income * 3)

    advice = f"""
# 📊 Financial Health Score

**{score}/100**

---

# 💰 Income Summary

- Monthly Income: ₹{income:,.2f}
- Total Expenses: ₹{total_expenses:,.2f}
- Remaining Balance: ₹{net_savings:,.2f}

---

# 🚨 Alerts

{chr(10).join("- " + alert for alert in alerts)}

---

# 💡 Savings Analysis

- Expense Ratio: **{expense_ratio:.1f}%**
- Savings Ratio: **{savings_ratio:.1f}%**

"""

    if net_savings >= savings_goal:
        advice += "\n✅ You are currently achieving your savings goal.\n"
    else:
        advice += (
            f"\n⚠️ You need another ₹{(savings_goal - net_savings):,.2f} "
            "to reach your monthly savings goal.\n"
        )

    advice += f"""

---

# 🛡 Emergency Fund

Recommended Emergency Fund:

**₹{emergency_fund:,.2f}**

Aim to save 3–6 months of expenses.

---

# 🎯 Financial Tips

- Follow the 50/30/20 budgeting rule.
- Automate monthly savings.
- Reduce unnecessary subscriptions.
- Track every expense weekly.
- Review your budget every month.

---

# 📅 Weekly Recommendation

Review your expenses every Sunday and categorize new transactions.

---

# 📅 Monthly Recommendation

Compare this month's expenses with the previous month and identify areas for improvement.
"""

    return advice