from decimal import Decimal, InvalidOperation
 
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
 
from sqlalchemy import or_
from sqlalchemy.exc import IntegrityError
 
from .extensions import db
from .models import Product
 
 
products_bp = Blueprint(
    "products",
    __name__,
    url_prefix="/products"
)
 
 
def get_owned_product(product_id):
    """Return a product only if it belongs to the logged-in user."""
    product = Product.query.filter_by(
        id=product_id,
        owner_id=current_user.id
    ).first()
 
    if product is None:
        abort(404)
 
    return product
 
 
@products_bp.route("/")
@login_required
def list_products():
 
    search = request.args.get("search", "").strip()
 
    query = Product.query.filter_by(
        owner_id=current_user.id
    )
 
    if search:
        pattern = f"%{search}%"
 
        query = query.filter(
            or_(
                Product.name.ilike(pattern),
                Product.sku.ilike(pattern),
                Product.category.ilike(pattern)
            )
        )
 
    products = query.order_by(
        Product.created_at.desc()
    ).all()
 
    return render_template(
        "products/list.html",
        products=products,
        search=search
    )
 
 
@products_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_product():
 
    if request.method == "POST":
 
        try:
            sku = request.form.get("sku", "").strip()
            name = request.form.get("name", "").strip()
            category = request.form.get("category", "").strip()
            description = request.form.get("description", "").strip()
 
            price = Decimal(request.form.get("price", "0"))
            quantity = int(request.form.get("quantity", "0"))
            reorder_level = int(
                request.form.get("reorder_level", "10")
            )
 
            if not sku or not name:
                raise ValueError("SKU and name are required.")
 
            if not price.is_finite() or price < 0:
                raise ValueError("Enter a valid non-negative price.")
 
            if quantity < 0 or reorder_level < 0:
                raise ValueError("Stock values cannot be negative.")
 
            # SKU is currently globally unique in the database.
            existing = Product.query.filter_by(owner_id=current_user.id,sku=sku).first()
 
            if existing:
                flash(
                    "SKU already exists. Please use another SKU.",
                    "danger"
                )
                return render_template(
                    "products/form.html",
                    product=None
                )
 
            product = Product(
                owner_id=current_user.id,
                sku=sku,
                name=name,
                category=category,
                description=description,
                price=price,
                quantity=quantity,
                reorder_level=reorder_level
            )
 
            db.session.add(product)
            db.session.commit()
 
            flash("Product added successfully.", "success")
 
            return redirect(
                url_for("products.list_products")
            )
 
        except (ValueError, InvalidOperation):
            db.session.rollback()
            flash(
                "Please enter valid product details.",
                "danger"
            )
 
        except IntegrityError:
            db.session.rollback()
            flash(
                "Unable to save product. Check whether the SKU is already used.",
                "danger"
            )
 
        except Exception:
            db.session.rollback()
            flash("Unable to save the product.", "danger")
 
    return render_template(
        "products/form.html",
        product=None
    )
 
 
@products_bp.route("/edit/<int:product_id>", methods=["GET", "POST"])
@login_required
def edit_product(product_id):
 
    product = get_owned_product(product_id)
 
    if request.method == "POST":
 
        try:
            sku = request.form.get("sku", "").strip()
            name = request.form.get("name", "").strip()
 
            category = request.form.get("category", "").strip()
            description = request.form.get("description", "").strip()
 
            price = Decimal(request.form.get("price", "0"))
            quantity = int(request.form.get("quantity", "0"))
            reorder_level = int(
                request.form.get("reorder_level", "10")
            )
 
            if not sku or not name:
                raise ValueError("SKU and name are required.")
 
            if not price.is_finite() or price < 0:
                raise ValueError("Enter a valid price.")
 
            if quantity < 0 or reorder_level < 0:
                raise ValueError("Stock values cannot be negative.")

            duplicate = Product.query.filter(
                Product.owner_id == current_user.id,
                Product.sku == sku,
                Product.id != product.id
            ).first()
 
 
              
            if duplicate:
                flash(
                    "SKU already exists. Please use another SKU.",
                    "danger"
                )
 
                return render_template(
                    "products/form.html",
                    product=product
                )
 
            product.sku = sku
            product.name = name
            product.category = category
            product.description = description
            product.price = price
            product.quantity = quantity
            product.reorder_level = reorder_level
 
            db.session.commit()
 
            flash("Product updated successfully.", "success")
 
            return redirect(
                url_for("products.list_products")
            )
 
        except (ValueError, InvalidOperation):
            db.session.rollback()
            flash(
                "Please enter valid product details.",
                "danger"
            )
 
        except IntegrityError:
            db.session.rollback()
            flash(
                "Unable to update product. Check whether the SKU is already used.",
                "danger"
            )
 
        except Exception:
            db.session.rollback()
            flash("Unable to update the product.", "danger")
 
    return render_template(
        "products/form.html",
        product=product
    )
 
 
@products_bp.route("/delete/<int:product_id>", methods=["POST"])
@login_required
def delete_product(product_id):
 
    product = get_owned_product(product_id)
 
    if product.order_items or product.stock_movements:
        flash(
            "This product has transaction history and cannot be deleted.",
            "warning"
        )
 
    else:
        db.session.delete(product)
        db.session.commit()
 
        flash("Product deleted successfully.", "success")
 
    return redirect(
        url_for("products.list_products")
    )

