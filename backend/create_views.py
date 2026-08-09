from app import create_app
from database import db

app = create_app()

with app.app_context():
    # Read and execute the SQL file
    with open('create_missing_views.sql', 'r') as f:
        sql_content = f.read()
    
    # Split by semicolons and execute each statement
    statements = [s.strip() for s in sql_content.split(';') if s.strip() and not s.strip().startswith('--')]
    
    for statement in statements:
        try:
            db.session.execute(db.text(statement))
            db.session.commit()
        except Exception as e:
            print(f"Statement: {statement[:50]}...")
            print(f"Error: {e}\n")
    
    print("✅ Missing views created successfully!")
    print("\nVerifying...")
    
    # Check if views exist now
    result = db.session.execute(db.text("""
        SELECT TABLE_NAME FROM information_schema.VIEWS 
        WHERE TABLE_SCHEMA = 'movie_booking_db'
    """))
    
    views = [row[0] for row in result]
    print(f"\nViews in database: {len(views)}")
    for view in views:
        print(f"  ✅ {view}")
