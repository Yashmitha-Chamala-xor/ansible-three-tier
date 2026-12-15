from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort
)
 
from flask_login import login_required, current_user
 
from sqlalchemy.exc import SQLAlchemyError
 
from .models import Order, Product
from .services.order_service import create_order
from .extensions import db
 
 
orders_bp = Blueprint(
    "orders",
    __name__,
    url_prefix="/orders"
)
 
 
@orders_bp.route("/")
@login_required
def list_orders():
 
    # Display only orders created by the logged-in user.
    orders = Order.query.filter_by(
        created_by=current_user.id
    ).order_by(
        Order.created_at.desc()
    ).all()
 
    return render_template(
        "orders/list.html",
        orders=orders
    )
 
 
@orders_bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
 
    # Only show products belonging to the logged-in user.
    products = Product.query.filter(
        Product.owner_id == current_user.id,
        Product.quantity > 0
    ).order_by(
        Product.name
    ).all()
 
    if request.method == "POST":
 
        customer_name = request.form.get(
            "customer_name", ""
        ).strip()
 
        customer_email = request.form.get(
            "customer_email", ""
        ).strip()
 
        items = {}
 
        try:
            if not customer_name:
                raise ValueError("Customer name is required.")
 
            # Read quantities only for this user's products.
            for product in products:
 
                quantity = int(
                    request.form.get(
                        f"quantity_{product.id}",
                        "0"
                    )
                )
 
                if quantity < 0:
                    raise ValueError(
                        "Product quantity cannot be negative."
                    )
 
                if quantity > 0:
                    items[product.id] = quantity
 
            order = create_order(
                customer_name,
                customer_email,
                items,
                current_user.id
            )
 
            flash(
                f"Order {order.order_number} created successfully.",
                "success"
            )
 
            return redirect(
                url_for(
                    "orders.detail",
                    order_id=order.id
                )
            )
 
        except (ValueError, TypeError) as error:
            db.session.rollback()
            flash(str(error), "danger")
 
        except SQLAlchemyError:
            db.session.rollback()
            flash(
                "Database error while creating the order.",
                "danger"
            )
 
        except Exception:
            db.session.rollback()
            flash(
                "Unable to create the order.",
                "danger"
            )
 
    return render_template(
        "orders/create.html",
        products=products
    )
 
 
@orders_bp.route("/<int:order_id>")
@login_required
def detail(order_id):
 
    # A user can access only their own order.
    order = Order.query.filter_by(
        id=order_id,
        created_by=current_user.id
    ).first()
 
    if order is None:
        abort(404)
 
    return render_template(
        "orders/detail.html",
        order=order
    )
 
 
@orders_bp.route(
    "/<int:order_id>/complete",
    methods=["POST"]
)
@login_required
def complete_order(order_id):
 
    # Verify ownership before changing order status.
    order = Order.query.filter_by(
        id=order_id,
        created_by=current_user.id
    ).first()
 
    if order is None:
        abort(404)
 
    if order.status != "pending":
        flash(
            "Only pending orders can be completed.",
            "warning"
        )
 
        return redirect(
            url_for(
                "orders.detail",
                order_id=order.id
            )
        )
 
    try:
        order.status = "completed"
        db.session.commit()
 
        flash(
            "Order marked as completed successfully!",
            "success"
        )
 
    except SQLAlchemyError:
        db.session.rollback()
 
        flash(
            "Unable to complete the order.",
            "danger"
        )
 
    return redirect(
        url_for(
            "orders.detail",
            order_id=order.id
        )
    )

