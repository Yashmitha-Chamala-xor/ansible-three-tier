import os
import getpass
 
from stockflow import create_app
from stockflow.extensions import db
from stockflow.models import User
 
 
app = create_app()
 
with app.app_context():
 
    username = input("Admin username: ").strip()
    email = input("Admin email: ").strip()
    password = getpass.getpass("Admin password: ")
 
    if not username or not email or not password:
        raise SystemExit("All fields are required.")
 
    if User.query.filter_by(username=username).first():
        raise SystemExit("Username already exists.")
 
    if User.query.filter_by(email=email).first():
        raise SystemExit("Email already exists.")
 
    admin = User(
        username=username,
        email=email,
        role="admin",
        is_active=True
    )
 
    admin.set_password(password)
 
    db.session.add(admin)
    db.session.commit()
 
    print("Administrator created successfully.")
 
