from app import create_app
from database import db
from sqlalchemy import text

app = create_app()

with app.app_context():
    print("Checking booking table structure...\n")
    
    # Get table structure
    result = db.session.execute(text("DESCRIBE booking"))
    
    print("Booking table columns:")
    for row in result:
        print(f"  Column: {row[0]:<20} Type: {row[1]}")
    
    print("\n" + "="*60)
    print("Checking sp_cancel_booking procedure...")
    print("="*60)
    
    # Show procedure definition
    result = db.session.execute(text("""
        SHOW CREATE PROCEDURE sp_cancel_booking
    """))
    
    proc_def = result.fetchone()
    print("\nProcedure Definition:")
    print(proc_def[2])
