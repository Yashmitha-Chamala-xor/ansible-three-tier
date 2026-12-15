from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func
 
from .models import Product, Order
from .extensions import db
 
dashboard_bp = Blueprint("dashboard", __name__)
 
 
@dashboard_bp.route("/")
@login_required
def index():
 
    # Count only products belonging to the logged-in user
    total_products = Product.query.filter_by(
        owner_id=current_user.id
    ).count()
 
    # Count only orders created by the logged-in user
    total_orders = Order.query.filter_by(
        created_by=current_user.id
    ).count()
 
    # Calculate completed sales for the logged-in user only
    total_revenue = db.session.query(
        func.coalesce(func.sum(Order.total_amount), 0)
    ).filter(
        Order.created_by == current_user.id,
        Order.status == "completed"
    ).scalar()
 
    # Count low-stock products belonging to the logged-in user
    low_stock_count = Product.query.filter(
        Product.owner_id == current_user.id,
        Product.quantity <= Product.reorder_level
    ).count()
 
    return render_template(
        "dashboard.html",
        total_products=total_products,
        total_orders=total_orders,
        total_revenue=total_revenue,
        low_stock_count=low_stock_count
    )
