 
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)
 
from flask_login import login_required, current_user
 
from sqlalchemy.exc import SQLAlchemyError
 
from .extensions import db
from .models import Product, StockMovement
 
 
inventory_bp = Blueprint(
    "inventory",
    __name__,
    url_prefix="/inventory"
)
 
 
@inventory_bp.route("/")
@login_required
def list_inventory():
 
    # Show only products owned by the logged-in user.
    products = Product.query.filter_by(
        owner_id=current_user.id
    ).order_by(
        Product.name
    ).all()
 
    # Show only stock movements recorded by this user.
    movements = StockMovement.query.filter_by(
        user_id=current_user.id
    ).order_by(
        StockMovement.created_at.desc()
    ).limit(50).all()
 
    return render_template(
        "inventory/list.html",
        products=products,
        movements=movements
    )
 
 
@inventory_bp.route("/update", methods=["POST"])
@login_required
def update_stock():
 
    try:
        product_id = int(request.form.get("product_id", ""))
        quantity = int(request.form.get("quantity", ""))
 
        movement_type = request.form.get(
            "movement_type",
            ""
        )
 
        reference = request.form.get(
            "reference",
            ""
        ).strip()
 
        # Important: verify product ownership before changing stock.
        product = Product.query.filter_by(
            id=product_id,
            owner_id=current_user.id
        ).first()
 
        if product is None:
            flash("Product not found.", "danger")
            return redirect(
                url_for("inventory.list_inventory")
            )
 
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero.")
 
        if movement_type == "stock_in":
 
            product.quantity += quantity
            movement_quantity = quantity
 
        elif movement_type == "stock_out":
 
            if quantity > product.quantity:
                raise ValueError("Insufficient stock.")
 
            product.quantity -= quantity
            movement_quantity = -quantity
 
        else:
            raise ValueError("Invalid movement type.")
 
        movement = StockMovement(
            product_id=product.id,
            user_id=current_user.id,
            movement_type=movement_type,
            quantity=movement_quantity,
            reference=reference
        )
 
        db.session.add(movement)
        db.session.commit()
 
        flash(
            "Inventory updated successfully.",
            "success"
        )
 
    except (ValueError, TypeError):
        db.session.rollback()
        flash(
            "Invalid inventory information.",
            "danger"
        )
 
    except SQLAlchemyError:
        db.session.rollback()
        flash(
            "Database error while updating inventory.",
            "danger"
        )
 
    return redirect(
        url_for("inventory.list_inventory")
    )
 

