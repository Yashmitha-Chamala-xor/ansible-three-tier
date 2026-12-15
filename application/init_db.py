from stockflow import create_app
from stockflow.extensions import db
 
app = create_app()
 
with app.app_context():
    db.create_all()
    print("StockFlow development database created successfully.")
