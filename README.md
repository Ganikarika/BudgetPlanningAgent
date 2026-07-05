# AI-Powered Budget Planning Agent 🤖💰

A complete, professional, and modular personal finance management web application built with **Flask**, **SQLAlchemy**, **Pandas**, **Chart.js**, and **OpenAI GPT API** — designed as a final-year college project.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🔐 User Authentication | Secure registration, login, logout with password hashing (Werkzeug) |
| 💰 Income Tracking | Add, edit, delete income records with source and date |
| 🧾 Expense Tracking | Full CRUD with search, filter by category/date, and pagination |
| 📊 Budget Planner | 50/30/20 rule (fully customizable) with recommended vs actual bar comparisons |
| 🎯 Savings Goals | Create goals, track progress with visual progress bars |
| 📈 Reports & Analytics | Pandas-powered category rankings, savings growth history |
| 📄 PDF/CSV Export | Professional PDF via ReportLab, raw CSV data downloads |
| 🤖 AI Financial Advisor | OpenAI GPT-powered analysis with offline rule-based fallback |
| 🌙 Dark Mode | Full light/dark theme toggle with localStorage persistence |
| 📱 Responsive Design | Mobile-first Bootstrap 5 layout with premium glassmorphism UI |
| 📉 Interactive Charts | 5 Chart.js visualizations loaded asynchronously from REST endpoints |

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.12+, Flask 3.x, Flask-SQLAlchemy |
| **Frontend** | HTML5, CSS3, Bootstrap 5, JavaScript ES6, Chart.js |
| **Database** | MySQL (primary) with SQLite fallback |
| **ORM** | SQLAlchemy with PyMySQL driver |
| **AI** | OpenAI GPT-3.5-turbo / GPT-4o via Python SDK |
| **Data Analysis** | Pandas 2.x |
| **PDF Generation** | ReportLab |

---

## 📁 Project Structure

```
BudgetPlanningAgent/
├── app.py                  # Flask app factory and entry point
├── config.py               # Configuration (env vars, paths, limits)
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── database.sql            # MySQL schema creation script
├── README.md               # Project documentation
│
├── models/                 # SQLAlchemy ORM Models
│   ├── user.py             # User model (auth + relationships)
│   ├── income.py           # Income model
│   ├── expense.py          # Expense model
│   ├── budget.py           # Budget config model
│   └── saving.py           # Savings goals model
│
├── routes/                 # Flask Blueprint route handlers
│   ├── auth.py             # Register, Login, Logout, Profile
│   ├── dashboard.py        # Dashboard + Chart.js API endpoints
│   ├── income.py           # Income CRUD
│   ├── expense.py          # Expense CRUD with filters/pagination
│   ├── budget.py           # Budget calculations and configuration
│   ├── reports.py          # Reports + PDF/CSV export
│   └── savings.py          # Savings goals CRUD
│
├── utils/                  # Utility modules
│   ├── db.py               # SQLAlchemy instance
│   ├── helpers.py          # Auth decorators, date parsers
│   ├── budget_calculator.py# 50/30/20 allocation calculator
│   ├── ai_advisor.py       # OpenAI API + fallback advisor
│   └── chart.py            # Chart.js data formatters
│
├── services/               # Business logic services
│   ├── analysis.py         # Pandas financial analysis
│   └── recommendation.py  # Rule-based local recommendations
│
├── templates/              # Jinja2 HTML Templates
│   ├── base.html           # Main layout shell (sidebar, dark mode, flash)
│   ├── index.html          # Public landing page
│   ├── login.html          # Login form
│   ├── register.html       # Registration form
│   ├── dashboard.html      # Main financial dashboard
│   ├── income.html         # Income management
│   ├── expenses.html       # Expense management with filters
│   ├── budget.html         # Budget planner
│   ├── savings.html        # Savings goals tracker
│   ├── reports.html        # Analytics and exports
│   ├── profile.html        # User profile settings
│   ├── edit_income.html    # Income edit form
│   ├── edit_expense.html   # Expense edit form
│   ├── 404.html            # 404 error page
│   └── 500.html            # 500 error page
│
├── static/
│   ├── css/
│   │   └── style.css       # Custom CSS (glassmorphism, dark mode, animations)
│   ├── js/
│   │   └── script.js       # Theme toggle, Chart.js, loading spinner
│   └── images/
│       └── profiles/       # User uploaded profile photos
│
└── instance/               # Auto-created for SQLite fallback db
```

---

## ⚙️ Installation Guide

### Prerequisites
- Python 3.12+
- pip
- MySQL Server 8.x (or use SQLite fallback — no MySQL required)
- OpenAI API Key (optional — offline fallback advisor is built-in)

### Step 1: Clone / Extract the Project

```bash
cd BudgetPlanningAgent
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Copy the example env file:
```bash
copy .env.example .env       # Windows
cp .env.example .env         # macOS/Linux
```

Open `.env` and fill in your values:
```env
SECRET_KEY=some_very_secure_random_key_here
DATABASE_URL=mysql+pymysql://root:yourpassword@localhost:3306/budget_agent
OPENAI_API_KEY=sk-your-openai-key-here
```

> **Note:** If you leave `DATABASE_URL` empty, the app automatically falls back to a local SQLite file (`instance/budget_agent.db`) — no MySQL required for testing.

---

## 🗄️ MySQL Configuration

### Step 1: Create the Database

Log in to MySQL and run:
```sql
CREATE DATABASE budget_agent;
```

Or run the provided SQL script:
```bash
mysql -u root -p < database.sql
```

### Step 2: Update .env

Set your MySQL credentials in `.env`:
```
DATABASE_URL=mysql+pymysql://root:yourpassword@localhost:3306/budget_agent
```

> The app uses SQLAlchemy's `db.create_all()` on startup to auto-create all tables.

---

## 🤖 OpenAI API Setup

1. Create an account at [platform.openai.com](https://platform.openai.com)
2. Navigate to **API Keys** and create a new secret key
3. Add it to your `.env` file:
   ```
   OPENAI_API_KEY=sk-proj-xxxxxxxxxxxx
   ```
4. The model used is `gpt-3.5-turbo` (configurable in `utils/ai_advisor.py`)

> **No API key?** The app includes a full rule-based offline fallback advisor that works without any API key.

---

## 🚀 Running the Application

```bash
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 🗃️ Database Schema (ER Overview)

```
users (user_id PK, name, email UNIQUE, password, created_at)
  │
  ├── income (income_id PK, user_id FK, amount, source, date)
  ├── expenses (expense_id PK, user_id FK, category, amount, description, date)
  ├── budget (budget_id PK, user_id FK UNIQUE, monthly_income, fixed_expenses,
  │           recommended_budget, remaining_amount,
  │           needs_percentage, wants_percentage, savings_percentage)
  └── savings (saving_id PK, user_id FK, goal, target_amount, current_amount, deadline)
```

---

## 📡 REST API Endpoints (Chart.js Data)

| Endpoint | Method | Description |
|---|---|---|
| `/api/chart/expense-by-category` | GET | Expense totals grouped by category |
| `/api/chart/monthly-spending` | GET | Monthly expense totals (last 6 months) |
| `/api/chart/income-vs-expense` | GET | Current month income vs total expenses |
| `/api/chart/savings-progress` | GET | Savings goals target vs current amounts |
| `/api/chart/budget-distribution` | GET | Recommended vs actual Needs/Wants/Savings |

All endpoints return JSON and require an active user session.

---

## 💡 Budget Logic

| Allocation | Default % | Example (₹60,000 income) |
|---|---|---|
| Needs (Food, Rent, Bills, Healthcare) | 50% | ₹30,000 |
| Wants (Shopping, Travel, Entertainment, Education, Other) | 30% | ₹18,000 |
| Savings | 20% | ₹12,000 |

Percentages are fully customizable per user in the Budget Module. System validates that all three must sum to exactly 100%.

---

## 🧠 AI Financial Advisor

The AI module (`utils/ai_advisor.py`) sends a structured prompt to OpenAI GPT containing:
- Monthly income
- Expenses by category
- Savings goal targets
- Fixed expense baseline

It returns:
- **Financial Health Score** (0–100)
- **Overspending Alerts**
- **Emergency Fund Advice**
- **Saving Tips & Improvements**
- **Weekly & Monthly Recommendations**
- **Motivational Financial Guidance**

The dashboard caches the response in the user session to avoid repeated API calls on each page load. Use the **"Refresh Insights"** button to regenerate advice.

---

## 🔮 Future Enhancements

- [ ] Bank account statement import (CSV/PDF parser)
- [ ] Multi-currency support with live exchange rates
- [ ] Email digest notifications (weekly budget summary)
- [ ] Mobile app (React Native) connected to the Flask REST API
- [ ] Investment portfolio tracker with market data integration
- [ ] Recurring transactions automation (subscription tracking)
- [ ] Budget sharing for couples/families
- [ ] Gamification (achievement badges for savings milestones)

---

## 📸 Screenshots

> Deploy the app locally and navigate to `/dashboard` to view the live UI.

---

## 👨‍💻 Author

Developed as a Final Year College Project demonstrating full-stack web development with AI integration, data analysis, and production-ready Flask architecture.

---

## 📜 License

This project is intended for educational purposes.
