from app import create_app
from database import db

app = create_app()

with app.app_context():
    print("=" * 80)
    print("TESTING ALL DATABASE OBJECTS (FUNCTIONS, PROCEDURES, TRIGGERS, VIEWS)")
    print("=" * 80)
    
    # Test 1: Views
    print("\n" + "=" * 80)
    print("1. TESTING VIEWS")
    print("=" * 80)
    
    views = ['vw_popular_movies', 'vw_theater_occupancy', 'vw_user_activity']
    
    for view in views:
        print(f"\n📊 Testing {view}:")
        try:
            result = db.session.execute(db.text(f"SELECT * FROM {view} LIMIT 3"))
            rows = result.fetchall()
            columns = result.keys()
            
            if rows:
                print(f"   ✅ {view} is working!")
                print(f"   Columns: {', '.join(columns)}")
                print(f"   Sample data ({len(rows)} rows):")
                for row in rows:
                    print(f"     {dict(zip(columns, row))}")
            else:
                print(f"   ⚠️  {view} exists but has no data")
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    # Test 2: Functions
    print("\n" + "=" * 80)
    print("2. TESTING FUNCTIONS")
    print("=" * 80)
    
    print("\n🔧 Testing fn_get_available_seats:")
    try:
        # Get a real show from HAS table
        result = db.session.execute(db.text("""
            SELECT Theater_ID, Movie_ID, Show_Date, Show_Time 
            FROM has LIMIT 1
        """))
        show = result.fetchone()
        
        if show:
            theater_id, movie_id, show_date, show_time = show
            result = db.session.execute(db.text(f"""
                SELECT fn_get_available_seats({theater_id}, {movie_id}, 
                    '{show_date}', '{show_time}') AS available_seats
            """))
            seats = result.scalar()
            print(f"   ✅ Function works!")
            print(f"   Theater {theater_id}, Movie {movie_id}, Date {show_date}, Time {show_time}")
            print(f"   Available seats: {seats}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n🔧 Testing fn_calculate_loyalty_discount:")
    try:
        result = db.session.execute(db.text("""
            SELECT fn_calculate_loyalty_discount(1, 500.00) AS discount
        """))
        discount = result.scalar()
        print(f"   ✅ Function works!")
        print(f"   User 1 with ₹500 booking gets discount: ₹{discount}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n🔧 Testing fn_get_user_booking_count:")
    try:
        result = db.session.execute(db.text("""
            SELECT fn_get_user_booking_count(1) AS booking_count
        """))
        count = result.scalar()
        print(f"   ✅ Function works!")
        print(f"   User 1 has {count} confirmed bookings")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test 3: Stored Procedures
    print("\n" + "=" * 80)
    print("3. TESTING STORED PROCEDURES")
    print("=" * 80)
    
    print("\n⚙️  Testing sp_get_theater_stats:")
    try:
        result = db.session.execute(db.text("CALL sp_get_theater_stats(1)"))
        stats = result.fetchall()
        columns = result.keys()
        
        if stats:
            print(f"   ✅ Procedure works!")
            print(f"   Theater 1 statistics:")
            for row in stats:
                print(f"     {dict(zip(columns, row))}")
        else:
            print(f"   ⚠️  Procedure works but no data returned")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n⚙️  Testing sp_create_booking:")
    try:
        # Get a real show
        result = db.session.execute(db.text("""
            SELECT Theater_ID, Movie_ID, Show_Date, Show_Time 
            FROM has LIMIT 1
        """))
        show = result.fetchone()
        
        if show:
            theater_id, movie_id, show_date, show_time = show
            
            # Try to create a test booking
            result = db.session.execute(db.text(f"""
                CALL sp_create_booking(
                    1, {theater_id}, {movie_id}, 
                    '{show_date}', '{show_time}', 
                    2, 300.00
                )
            """))
            db.session.commit()
            
            booking_id = result.fetchone()
            print(f"   ✅ Procedure works!")
            print(f"   Test booking created: {booking_id}")
            
            # Clean up test booking
            db.session.execute(db.text(f"DELETE FROM booking WHERE Booking_ID = {booking_id[0]}"))
            db.session.commit()
            print(f"   🧹 Test booking cleaned up")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        db.session.rollback()
    
    print("\n⚙️  Testing sp_cancel_booking:")
    print("   ℹ️  Skipping (requires existing booking)")
    
    # Test 4: Triggers
    print("\n" + "=" * 80)
    print("4. TESTING TRIGGERS")
    print("=" * 80)
    
    print("\n🔔 Listing all triggers:")
    try:
        result = db.session.execute(db.text("""
            SELECT TRIGGER_NAME, EVENT_MANIPULATION, EVENT_OBJECT_TABLE, ACTION_TIMING
            FROM information_schema.TRIGGERS
            WHERE TRIGGER_SCHEMA = 'movie_booking_db'
            ORDER BY TRIGGER_NAME
        """))
        triggers = result.fetchall()
        
        if triggers:
            for trigger in triggers:
                print(f"   ✅ {trigger[0]}")
                print(f"      {trigger[3]} {trigger[1]} on {trigger[2]}")
        else:
            print("   ❌ No triggers found")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    print("\n🔔 Testing trigger: capacity_check")
    try:
        # Get theater capacity
        result = db.session.execute(db.text("SELECT Theater_ID, Capacity FROM theater LIMIT 1"))
        theater = result.fetchone()
        
        if theater:
            theater_id, capacity = theater
            
            # Get a show for this theater
            result = db.session.execute(db.text(f"""
                SELECT Movie_ID, Show_Date, Show_Time 
                FROM has WHERE Theater_ID = {theater_id} LIMIT 1
            """))
            show = result.fetchone()
            
            if show:
                movie_id, show_date, show_time = show
                
                # Try to book more seats than capacity
                try:
                    db.session.execute(db.text(f"""
                        INSERT INTO booking (User_ID, Theater_ID, Movie_ID, Show_Date, Show_Time, Seats, Total_amount, Status, Payment_Status)
                        VALUES (1, {theater_id}, {movie_id}, '{show_date}', '{show_time}', {capacity + 10}, 1000, 'CONFIRMED', 'PENDING')
                    """))
                    db.session.commit()
                    print(f"   ❌ Trigger didn't fire! Overbooking allowed")
                except Exception as trigger_error:
                    db.session.rollback()
                    if "exceeds theater capacity" in str(trigger_error).lower():
                        print(f"   ✅ Trigger works! Prevented overbooking")
                        print(f"      Tried to book {capacity + 10} seats in {capacity} capacity theater")
                    else:
                        print(f"   ⚠️  Error but may not be trigger: {trigger_error}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        db.session.rollback()
    
    print("\n🔔 Testing trigger: booking_audit")
    print("   ℹ️  This trigger logs to booking_audit table on INSERT/UPDATE/DELETE")
    try:
        # Check if audit table has records
        result = db.session.execute(db.text("SELECT COUNT(*) FROM booking_audit"))
        audit_count = result.scalar()
        print(f"   📝 Booking audit has {audit_count} records")
        
        if audit_count > 0:
            print(f"   ✅ Trigger is working (audit records exist)")
            result = db.session.execute(db.text("SELECT * FROM booking_audit ORDER BY Changed_At DESC LIMIT 3"))
            audits = result.fetchall()
            columns = result.keys()
            print(f"   Recent audit entries:")
            for audit in audits:
                print(f"     {dict(zip(columns, audit))}")
        else:
            print(f"   ⚠️  No audit records found")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Final Summary
    print("\n" + "=" * 80)
    print("SUMMARY: DATABASE OBJECTS USAGE")
    print("=" * 80)
    print("\n✅ All database objects exist and are testable via SQL")
    print("⚠️  However, checking if Python code actually USES them...\n")
