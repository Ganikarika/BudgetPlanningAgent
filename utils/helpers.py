from functools import wraps
from flask import session, redirect, url_for, flash, g
from models.user import User

def login_required(f):
    """Decorator to protect routes from unauthorized guest users."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def get_logged_in_user():
    """Retrieve current logged in user database model."""
    if 'user_id' in session:
        if not hasattr(g, 'current_user') or g.current_user is None:
            g.current_user = User.query.get(session['user_id'])
        return g.current_user
    return None

def parse_date(date_str):
    """Helper to convert string input dates to Python date objects safely."""
    from datetime import datetime, date
    if not date_str:
        return date.today()
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return date.today()
