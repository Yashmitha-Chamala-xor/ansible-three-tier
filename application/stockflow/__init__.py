import os
 
from flask import Flask
from dotenv import load_dotenv
 
from .extensions import db, login_manager, csrf
 
 
def create_app():
 
    app = Flask(__name__)
 
    env_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", ".env")
    )
 
    load_dotenv(env_path)
 
    # Import Config only after loading environment variables.
    from config import Config
 
    app.config.from_object(Config)
 
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY is not configured")
 
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)
 
    login_manager.login_view = "auth.login"
    login_manager.login_message = "Please login to continue."
 
    from .models import load_user
 
    login_manager.user_loader(load_user)
 
    from .auth import auth_bp
    from .dashboard import dashboard_bp
    from .products import products_bp
    from .inventory import inventory_bp
    from .orders import orders_bp
    from .reports import reports_bp
 
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(orders_bp)
    app.register_blueprint(reports_bp)
 
    return app
 
