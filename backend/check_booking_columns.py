from app import create_app
from database import db
from sqlalchemy import text

app = create_app()

with app.app_context():
    # Check the actual columns in the Booking table
    result = db.session.execute(text("DESCRIBE Booking"))
    
    print("Booking table columns:")
    print("-" * 60)
    for row in result:
        print(f"{row[0]}: {row[1]}")
