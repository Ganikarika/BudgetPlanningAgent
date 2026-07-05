import os
from flask import Blueprint, render_template, redirect, url_for, request, flash, session, current_app
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash
from utils.db import db
from models.user import User
from models.budget import Budget
from utils.helpers import login_required, get_logged_in_user

auth_bp = Blueprint('auth', __name__)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))
        
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return render_template('register.html')
            
        # Check if user already exists
        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            flash("An account with this email already exists.", "danger")
            return render_template('register.html')
            
        # Create user
        new_user = User(name=name, email=email)
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        # Initialize default empty budget for the user
        default_budget = Budget(
            user_id=new_user.user_id,
            monthly_income=0.00,
            recommended_budget=0.00,
            remaining_amount=0.00,
            needs_percentage=50,
            wants_percentage=30,
            savings_percentage=20
        )
        db.session.add(default_budget)
        db.session.commit()
        
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for('auth.login'))
        
    return render_template('register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('dashboard.index'))
        
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session['user_id'] = user.user_id
            session['user_name'] = user.name
            flash(f"Welcome back, {user.name}!", "success")
            return redirect(url_for('dashboard.index'))
        else:
            flash("Invalid email or password.", "danger")
            
    return render_template('login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('auth.login'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = get_logged_in_user()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        new_password = request.form.get('password', '')
        
        if not name or not email:
            flash("Name and email are required.", "danger")
            profile_photo_exists = os.path.exists(os.path.join(current_app.config['UPLOAD_FOLDER'], f"profile_{user.user_id}.png"))
            return render_template('profile.html', user=user, profile_photo_exists=profile_photo_exists)
            
        # Check email uniqueness
        email_check = User.query.filter(User.email == email, User.user_id != user.user_id).first()
        if email_check:
            flash("Email address is already in use by another user.", "danger")
            profile_photo_exists = os.path.exists(os.path.join(current_app.config['UPLOAD_FOLDER'], f"profile_{user.user_id}.png"))
            return render_template('profile.html', user=user, profile_photo_exists=profile_photo_exists)
            
        user.name = name
        user.email = email
        session['user_name'] = name
        
        if new_password:
            user.set_password(new_password)
            
        # Handle profile photo upload
        file = request.files.get('profile_photo')
        if file and file.filename != '':
            if allowed_file(file.filename):
                filename = secure_filename(f"profile_{user.user_id}.png")
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                session['profile_photo_exists'] = True
                flash("Profile details and photo updated successfully!", "success")
            else:
                flash("Invalid image format. Allowed formats: PNG, JPG, JPEG, GIF.", "warning")
        else:
            flash("Profile details updated successfully!", "success")
            
        db.session.commit()
        return redirect(url_for('auth.profile'))
        
    profile_photo_exists = os.path.exists(os.path.join(current_app.config['UPLOAD_FOLDER'], f"profile_{user.user_id}.png"))
    return render_template('profile.html', user=user, profile_photo_exists=profile_photo_exists)
