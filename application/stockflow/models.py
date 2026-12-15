from datetime import datetime
from decimal import Decimal
 
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
 
from .extensions import db
 
 
# =====================================================
# USER MODEL
# =====================================================
 
class User(UserMixin, db.Model):
 
    __tablename__ = "users"
 
    id = db.Column(db.Integer, primary_key=True)
 
    username = db.Column(
        db.String(80),
        unique=True,
        nullable=False
    )
 
    email = db.Column(
        db.String(120),
        unique=True,
        nullable=False
    )
 
    password_hash = db.Column(
        db.String(255),
        nullable=False
    )
 
    role = db.Column(
        db.String(20),
        nullable=False,
        default="staff"
    )
 
    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )
 
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )
 
    products = db.relationship(
        "Product",
        back_populates="owner"
    )
 
    orders = db.relationship(
        "Order",
        back_populates="creator"
    )
 
    stock_movements = db.relationship(
        "StockMovement",
        back_populates="user"
    )
 
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
 
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
 
    def __repr__(self):
        return f"<User {self.username}>"
 
 
# =====================================================
# PRODUCT MODEL
# =====================================================
class Product(db.Model):
 
    __tablename__ = "products"
 
    __table_args__ = (
        db.UniqueConstraint(
            "owner_id",
            "sku",
            name="uq_product_owner_sku"
        ),
    )
 
    id = db.Column(db.Integer, primary_key=True)
 
    owner_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        index=True
    )
 
    sku = db.Column(
        db.String(50),
        nullable=False,
        index=True
    ) 
 
    name = db.Column(
        db.String(150),
        nullable=False,
        index=True
    )
 
    description = db.Column(
        db.Text
    )
 
    category = db.Column(
        db.String(100)
    )
 
    price = db.Column(
        db.Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00")
    )
 
    quantity = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )
 
    reorder_level = db.Column(
        db.Integer,
        nullable=False,
        default=10
    )
 
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )
 
    owner = db.relationship(
        "User",
        back_populates="products"
    )
 
    stock_movements = db.relationship(
        "StockMovement",
        back_populates="product"
    )
 
    order_items = db.relationship(
        "OrderItem",
        back_populates="product"
    )
 
    @property
    def is_low_stock(self):
        return self.quantity <= self.reorder_level
 
    def __repr__(self):
        return f"<Product {self.name}>"
 
 
# =====================================================
# STOCK MOVEMENT MODEL
# =====================================================
 
class StockMovement(db.Model):
 
    __tablename__ = "stock_movements"
 
    id = db.Column(db.Integer, primary_key=True)
 
    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.id"),
        nullable=False,
        index=True
    )
 
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )
 
    movement_type = db.Column(
        db.String(30),
        nullable=False
    )
 
    quantity = db.Column(
        db.Integer,
        nullable=False
    )
 
    reference = db.Column(
        db.String(150)
    )
 
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
        index=True
    )
 
    product = db.relationship(
        "Product",
        back_populates="stock_movements"
    )
 
    user = db.relationship(
        "User",
        back_populates="stock_movements"
    )
 
    def __repr__(self):
        return f"<StockMovement {self.movement_type}>"
 
 
# =====================================================
# ORDER MODEL
# =====================================================
 
class Order(db.Model):
 
    __tablename__ = "orders"
 
    id = db.Column(db.Integer, primary_key=True)
 
    order_number = db.Column(
        db.String(50),
        unique=True,
        nullable=False,
        index=True
    )
 
    customer_name = db.Column(
        db.String(120),
        nullable=False
    )
 
    customer_email = db.Column(
        db.String(120)
    )
 
    status = db.Column(
        db.String(30),
        nullable=False,
        default="pending",
        index=True
    )
 
    total_amount = db.Column(
        db.Numeric(12, 2),
        nullable=False,
        default=Decimal("0.00")
    )
 
    created_by = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False
    )
 
    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False,
        index=True
    )
 
    creator = db.relationship(
        "User",
        back_populates="orders"
    )
 
    items = db.relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete-orphan"
    )
 
    def __repr__(self):
        return f"<Order {self.order_number}>"
 
 
# =====================================================
# ORDER ITEM MODEL
# =====================================================
 
class OrderItem(db.Model):
 
    __tablename__ = "order_items"
 
    id = db.Column(db.Integer, primary_key=True)
 
    order_id = db.Column(
        db.Integer,
        db.ForeignKey("orders.id"),
        nullable=False,
        index=True
    )
 
    product_id = db.Column(
        db.Integer,
        db.ForeignKey("products.id"),
        nullable=False
    )
 
    quantity = db.Column(
        db.Integer,
        nullable=False
    )
 
    unit_price = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )
 
    subtotal = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )
 
    order = db.relationship(
        "Order",
        back_populates="items"
    )
 
    product = db.relationship(
        "Product",
        back_populates="order_items"
    )
 
    def __repr__(self):
        return f"<OrderItem {self.id}>"
 
 
# =====================================================
# FLASK-LOGIN USER LOADER
# =====================================================
 
def load_user(user_id):
 
    try:
        return db.session.get(User, int(user_id))
    except (ValueError, TypeError):
        return None

