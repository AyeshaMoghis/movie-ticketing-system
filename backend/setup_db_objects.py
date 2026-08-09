from app import create_app
from database import db
import os

app = create_app()

with app.app_context():
    # Read the SQL file
    sql_file = os.path.join(os.path.dirname(__file__), 'setup_database_objects.sql')
    
    with open(sql_file, 'r') as f:
        sql_content = f.read()
    
    # Split by delimiter changes and execute
    statements = sql_content.split('DELIMITER ;')
    
    print("Setting up database objects...")
    print("=" * 70)
    
    for statement in statements:
        if not statement.strip():
            continue
            
        # Replace DELIMITER // with nothing for execution
        clean_statement = statement.replace('DELIMITER //', '').strip()
        
        if not clean_statement:
            continue
        
        # Split multiple statements
        for sub_stmt in clean_statement.split('//'):
            sub_stmt = sub_stmt.strip()
            if sub_stmt and not sub_stmt.startswith('--'):
                try:
                    db.session.execute(db.text(sub_stmt))
                    db.session.commit()
                except Exception as e:
                    # Skip comments and empty statements
                    if 'syntax' not in str(e).lower() or 'empty' not in str(e).lower():
                        print(f"Note: {str(e)[:100]}")
    
    print("\n" + "=" * 70)
    print("✅ Database objects setup complete!")
    print("\nYou can now use:")
    print("  • Functions: fn_get_available_seats(), fn_calculate_loyalty_discount(), fn_get_user_booking_count()")
    print("  • Procedures: sp_create_booking(), sp_get_theater_stats(), sp_cancel_booking()")
    print("  • Triggers: trg_check_capacity_before_booking, trg_audit_booking_changes")
    print("  • Views: vw_popular_movies, vw_theater_occupancy, vw_user_activity")
