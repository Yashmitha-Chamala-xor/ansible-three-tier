 
from decimal import Decimal
 
from sqlalchemy import select
 
from ..extensions import db
from ..models import (
    Product,
    Order,
    OrderItem,
    StockMovement
)
 
 
def create_order(customer_name, customer_email, items, user_id):
 
    customer_name = (customer_name or "").strip()
    customer_email = (customer_email or "").strip()
 
    if not customer_name:
        raise ValueError("Customer name is required.")
 
    if not items:
        raise ValueError(
            "Order must contain at least one item."
        )
 
    try:
 
        # Create the order under the logged-in user.
        order = Order(
            order_number="TEMP",
            customer_name=customer_name,
            customer_email=customer_email or None,
            created_by=user_id,
            status="pending",
            total_amount=Decimal("0.00")
        )
 
        db.session.add(order)
        db.session.flush()
 
        # Generate a unique order number.
        order.order_number = f"SF-{order.id:06d}"
 
        total = Decimal("0.00")
 
        for product_id, quantity in items.items():
 
            if quantity <= 0:
                raise ValueError(
                    "Product quantity must be greater than zero."
                )
 
            # CRITICAL SECURITY CHECK:
            # The product must belong to the user creating this order.
            product = db.session.execute(
                select(Product)
                .where(
                    Product.id == product_id,
                    Product.owner_id == user_id
                )
                .with_for_update()
            ).scalar_one_or_none()
 
            if product is None:
                raise ValueError(
                    f"Product ID {product_id} does not belong "
                    "to your account or does not exist."
                )
 
            # Verify available stock.
            if product.quantity < quantity:
                raise ValueError(
                    f"Insufficient stock for {product.name}. "
                    f"Available: {product.quantity}, "
                    f"Requested: {quantity}."
                )
 
            unit_price = Decimal(product.price)
            subtotal = unit_price * quantity
 
            # Deduct purchased quantity.
            product.quantity -= quantity
 
            total += subtotal
 
            # Create order item.
            order_item = OrderItem(
                order_id=order.id,
                product_id=product.id,
                quantity=quantity,
                unit_price=unit_price,
                subtotal=subtotal
            )
 
            # Record the sale in stock movement history.
            movement = StockMovement(
                product_id=product.id,
                user_id=user_id,
                movement_type="sale",
                quantity=-quantity,
                reference=order.order_number
            )
 
            db.session.add(order_item)
            db.session.add(movement)
 
        # Save the final order amount.
        order.total_amount = total
 
        db.session.commit()
 
        return order
 
    except Exception:
        # Roll back the entire operation if anything fails.
        db.session.rollback()
        raise

