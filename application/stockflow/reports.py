from flask import Blueprint, render_template
from flask_login import login_required, current_user
from sqlalchemy import func
 
from .extensions import db
from .models import Product, Order
 
reports_bp = Blueprint(
    "reports",
    __name__,
    url_prefix="/reports"
)
 
 
@reports_bp.route("/")
@login_required
def index():
 
    # Total sales from this user's completed orders
    total_sales = db.session.query(
        func.coalesce(func.sum(Order.total_amount), 0)
    ).filter(
        Order.created_by == current_user.id,
        Order.status == "completed"
    ).scalar()
 
    # Completed orders belonging to this user
    completed_orders = Order.query.filter_by(
        created_by=current_user.id,
        status="completed"
    ).count()
 
    # Pending orders belonging to this user
    pending_orders = Order.query.filter_by(
        created_by=current_user.id,
        status="pending"
    ).count()
 
    # Low-stock products belonging to this user
    low_stock_products = Product.query.filter(
        Product.owner_id == current_user.id,
        Product.quantity <= Product.reorder_level
    ).order_by(
        Product.name
    ).all()
 
    # Inventory valuation for this user's products only
    inventory_value = db.session.query(
        func.coalesce(
            func.sum(Product.price * Product.quantity),
            0
        )
    ).filter(
        Product.owner_id == current_user.id
    ).scalar()
 
    return render_template(
        "reports/index.html",
        total_sales=total_sales,
        completed_orders=completed_orders,
        pending_orders=pending_orders,
        low_stock_products=low_stock_products,
        inventory_value=inventory_value
    )

