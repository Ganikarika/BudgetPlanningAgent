🤖💰 AI-Powered Budget Planning Agent

An AI-powered personal finance management web application built using Python, Flask, SQLite, SQLAlchemy, Pandas, Chart.js, Bootstrap, and the Groq API. The application helps users manage income, expenses, budgets, and savings goals while providing AI-generated financial recommendations based on their spending habits.

✨ Features
Feature	Description
🔐 User Authentication	Secure user registration, login, logout, and password hashing using Werkzeug
💰 Income Management	Add, edit, update, and delete income records
🧾 Expense Management	Record expenses with categories, edit, delete, search, and filter
📊 Budget Planning	Budget allocation based on the 50/30/20 budgeting rule
🎯 Savings Goals	Create savings goals and track progress visually
📈 Dashboard Analytics	Displays income, expenses, balance, and savings statistics
📉 Interactive Charts	Visualize financial data using Chart.js
🤖 AI Financial Advisor	Personalized financial advice generated using the Groq API
📑 Reports	Category-wise expense analysis and monthly financial summaries using Pandas
🌙 Dark Mode	Light/Dark theme toggle
📱 Responsive Design	Mobile-friendly interface built with Bootstrap 5
🛠️ Technology Stack
Layer	Technology
Backend	Python 3.x, Flask
Frontend	HTML5, CSS3, Bootstrap 5, JavaScript
Database	SQLite
ORM	SQLAlchemy
AI Integration	Groq API (Llama Models)
Data Analysis	Pandas
Charts	Chart.js
Authentication	Werkzeug Password Hashing
Version Control	Git & GitHub
Deployment	Railway / Render
📁 Project Structure
BudgetPlanningAgent/
│
├── app.py                     # Main Flask application
├── config.py                  # Application configuration
├── requirements.txt           # Project dependencies
├── README.md                  # Project documentation
│
├── models/
│   ├── user.py
│   ├── income.py
│   ├── expense.py
│   ├── budget.py
│   └── saving.py
│
├── routes/
│   ├── auth.py
│   ├── dashboard.py
│   ├── income.py
│   ├── expense.py
│   ├── budget.py
│   ├── reports.py
│   └── savings.py
│
├── services/
│   ├── ai_service.py
│   ├── chat_service.py
│   └── analysis.py
│
├── utils/
│   ├── db.py
│   ├── helpers.py
│   ├── budget_calculator.py
│   ├── ai_advisor.py
│   └── chart.py
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── income.html
│   ├── expenses.html
│   ├── budget.html
│   ├── savings.html
│   ├── reports.html
│   ├── profile.html
│   ├── edit_income.html
│   └── edit_expense.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── instance/
    └── budget_agent.db
⚙️ Installation
Prerequisites
Python 3.12+
pip
Groq API Key
Step 1: Clone the Repository
git clone <repository-url>
cd BudgetPlanningAgent
Step 2: Create Virtual Environment
Windows
python -m venv venv
venv\Scripts\activate
Linux / macOS
python3 -m venv venv
source venv/bin/activate
Step 3: Install Dependencies
pip install -r requirements.txt
Step 4: Configure Environment Variables

Create a .env file.

SECRET_KEY=your_secret_key

GROQ_API_KEY=your_groq_api_key

SQLite is automatically created when the application starts.

No additional database installation is required.

🚀 Run the Project
python app.py

Open your browser:

http://localhost:5000
🗄️ Database Schema

The project uses SQLite with SQLAlchemy ORM.

Users
user_id
name
email
password
created_at
Income
income_id
user_id
source
amount
date
Expenses
expense_id
user_id
category
amount
description
date
Budget
budget_id
user_id
monthly_income
recommended_budget
remaining_amount
needs_percentage
wants_percentage
savings_percentage
Savings
saving_id
user_id
goal
target_amount
current_amount
deadline
📊 Dashboard Features

The dashboard displays:

Total Income
Total Expenses
Current Balance
Savings Progress
Budget Distribution
Monthly Spending
Expense by Category
Income vs Expense
AI Financial Insights
📡 REST API Endpoints
Endpoint	Description
/api/chart/expense-by-category	Expense distribution by category
/api/chart/monthly-spending	Monthly expense analysis
/api/chart/income-vs-expense	Income vs expenses
/api/chart/savings-progress	Savings goal progress
/api/chart/budget-distribution	Recommended vs actual budget
💡 Budget Planning Logic

The application follows the 50/30/20 budgeting rule.

Category	Default Percentage
Needs	50%
Wants	30%
Savings	20%

Users can customize these percentages according to their financial goals.

🤖 AI Financial Advisor

The AI Advisor uses the Groq API with Llama models to analyze the user's financial information.

The AI considers:

Monthly Income
Total Expenses
Expense Categories
Savings Goals
Budget Distribution

It generates:

Spending Analysis
Overspending Alerts
Personalized Budget Recommendations
Savings Tips
Monthly Financial Advice
Motivational Financial Guidance
📈 Reports & Analytics

Using Pandas, the application provides:

Category-wise Expense Analysis
Monthly Spending Trends
Income vs Expense Reports
Savings Progress
Budget Utilization Reports
🔒 Security Features
Password Hashing (Werkzeug)
Session-Based Authentication
Protected Routes
Secure Form Validation
SQLAlchemy ORM to help prevent SQL injection
🚀 Future Enhancements
Bank Statement Import
Multi-Currency Support
Email Budget Reports
Mobile Application
Investment Portfolio Tracking
Recurring Expense Detection
Bill Payment Reminders
AI Expense Prediction
