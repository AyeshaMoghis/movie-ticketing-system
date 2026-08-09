from app import create_app
from database import db

app = create_app()

with app.app_context():
    result = db.session.execute(db.text("""
        SHOW TABLES
    """))
    
    tables = [row[0] for row in result]
    print("Tables in movie_booking_db:")
    print("=" * 50)
    for table in sorted(tables):
        print(f"  • {table}")
    
    print(f"\nTotal: {len(tables)} tables")
