 
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)
from flask_login import login_user, logout_user, login_required
from sqlalchemy import or_
 
from .extensions import db
from .models import User
 
auth_bp = Blueprint("auth", __name__, url_prefix="/auth")
 
 
@auth_bp.route("/")
def auth_home():
    return redirect(url_for("auth.login"))
 
 
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
 
        user = User.query.filter_by(username=username).first()
 
        if user and user.check_password(password) and user.is_active:
            login_user(user)
            flash("Login successful!", "success")
 
            next_page = request.args.get("next", "")
            if next_page.startswith("/") and not next_page.startswith("//"):
                return redirect(next_page)
 
            return redirect(url_for("dashboard.index"))
 
        flash("Invalid username or password.", "danger")
 
    return render_template("auth/login.html")
 
 
@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
 
        if not username or not email or not password:
            flash("All fields are required.", "danger")
 
        elif len(username) < 3:
            flash("Username must contain at least 3 characters.", "danger")
 
        elif len(password) < 8:
            flash("Password must contain at least 8 characters.", "danger")
 
        elif password != confirm_password:
            flash("Passwords do not match.", "danger")
 
        elif User.query.filter(
            or_(User.username == username, User.email == email)
        ).first():
            flash("Username or email already exists.", "danger")
 
        else:
            user = User(
                username=username,
                email=email,
                role="staff",
                is_active=True
            )
            user.set_password(password)
 
            try:
                db.session.add(user)
                db.session.commit()
 
                flash(
                    "Account created successfully. Please login.",
                    "success"
                )
                return redirect(url_for("auth.login"))
 
            except Exception:
                db.session.rollback()
                flash("Unable to create account. Please try again.", "danger")
 
    return render_template("auth/signup.html")
 
 
@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
 
