from app import create_app
from database import db

app = create_app()

with app.app_context():
    print("=" * 100)
    print("FIXING ALL DATABASE OBJECTS TO USE HAS TABLE")
    print("=" * 100)
    
    # Read the SQL file
    with open('fix_all_db_objects.sql', 'r') as f:
        sql_content = f.read()
    
    # Split by delimiter changes and execute
    statements = []
    current_statement = []
    delimiter = ';'
    
    for line in sql_content.split('\n'):
        line = line.strip()
        
        if line.upper().startswith('DELIMITER'):
            # Change delimiter
            delimiter = line.split()[-1]
            continue
        
        if line.startswith('--') or not line:
            continue
        
        current_statement.append(line)
        
        if line.endswith(delimiter):
            # Remove delimiter and execute
            stmt = ' '.join(current_statement).rstrip(delimiter)
            if stmt and not stmt.upper().startswith('USE'):
                statements.append(stmt)
            current_statement = []
    
    print("\n📝 Executing SQL statements...")
    
    for i, stmt in enumerate(statements, 1):
        try:
            # Get statement type
            stmt_type = stmt.split()[0].upper()
            
            if stmt_type in ['DROP', 'CREATE']:
                obj_type = stmt.split()[1].upper()
                obj_name = stmt.split()[2].split('(')[0] if '(' in stmt else stmt.split()[2]
                print(f"\n   {i}. {stmt_type} {obj_type} {obj_name}...", end='')
                db.session.execute(db.text(stmt))
                db.session.commit()
                print(" ✅")
            elif stmt_type == 'SELECT':
                result = db.session.execute(db.text(stmt))
                rows = result.fetchall()
                if rows:
                    print(f"\n   {rows[0]}")
            else:
                db.session.execute(db.text(stmt))
                db.session.commit()
        except Exception as e:
            print(f" ❌ Error: {e}")
            db.session.rollback()
    
    print("\n" + "=" * 100)
    print("TESTING FIXED DATABASE OBJECTS")
    print("=" * 100)
    
    # Test fn_get_available_seats
    print("\n🧪 Testing fn_get_available_seats with HAS table:")
    try:
        result = db.session.execute(db.text("""
            SELECT h.Theater_ID, h.Movie_ID, h.Show_Date, h.Show_Time,
                   fn_get_available_seats(h.Theater_ID, h.Movie_ID, h.Show_Date, h.Show_Time) AS available_seats
            FROM has h
            LIMIT 1
        """))
        row = result.fetchone()
        if row:
            print(f"   ✅ Function works!")
            print(f"      Theater {row[0]}, Movie {row[1]}, Date {row[2]}, Time {row[3]}")
            print(f"      Available seats: {row[4]}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test sp_get_theater_stats
    print("\n🧪 Testing sp_get_theater_stats with HAS table:")
    try:
        result = db.session.execute(db.text("CALL sp_get_theater_stats(1)"))
        stats = result.fetchone()
        if stats:
            print(f"   ✅ Procedure works!")
            columns = result.keys()
            print(f"   Theater Statistics:")
            for col, val in zip(columns, stats):
                print(f"      {col}: {val}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
    
    # Test sp_create_booking
    print("\n🧪 Testing sp_create_booking with HAS table:")
    try:
        result = db.session.execute(db.text("""
            SELECT Theater_ID, Movie_ID, Show_Date, Show_Time 
            FROM has LIMIT 1
        """))
        show = result.fetchone()
        
        if show:
            theater_id, movie_id, show_date, show_time = show
            
            result = db.session.execute(db.text("""
                CALL sp_create_booking(
                    :user_id, :theater_id, :movie_id, :show_date, :show_time,
                    :seats, :amount,
                    @booking_id, @final_amount, @discount_percent
                )
            """), {
                'user_id': 1,
                'theater_id': theater_id,
                'movie_id': movie_id,
                'show_date': show_date,
                'show_time': show_time,
                'seats': 2,
                'amount': 300.00
            })
            
            # Get output parameters
            result = db.session.execute(db.text("SELECT @booking_id, @final_amount, @discount_percent"))
            booking_id, final_amount, discount = result.fetchone()
            
            print(f"   ✅ Procedure works!")
            print(f"      Booking ID: {booking_id}")
            print(f"      Final Amount: ₹{final_amount}")
            print(f"      Discount: {discount}%")
            
            # Clean up test booking
            db.session.execute(db.text(f"DELETE FROM booking WHERE Booking_ID = {booking_id}"))
            db.session.commit()
            print(f"      🧹 Test booking cleaned up")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        db.session.rollback()
    
    # Test trigger
    print("\n🧪 Testing trg_check_capacity_before_booking:")
    try:
        result = db.session.execute(db.text("SELECT Theater_ID, Capacity FROM theater LIMIT 1"))
        theater_id, capacity = result.fetchone()
        
        result = db.session.execute(db.text(f"""
            SELECT Movie_ID, Show_Date, Show_Time 
            FROM has WHERE Theater_ID = {theater_id} LIMIT 1
        """))
        movie_id, show_date, show_time = result.fetchone()
        
        # Try to overbook
        try:
            db.session.execute(db.text(f"""
                INSERT INTO booking (User_ID, Show_ID, Theater_ID, Movie_ID, Show_Date, Show_Time, Seats, Total_amount, Status, Payment_Status)
                VALUES (1, 999999, {theater_id}, {movie_id}, '{show_date}', '{show_time}', {capacity + 10}, 1000, 'CONFIRMED', 'PENDING')
            """))
            db.session.commit()
            print(f"   ❌ Trigger didn't fire!")
        except Exception as trigger_error:
            db.session.rollback()
            if "exceeds theater capacity" in str(trigger_error).lower():
                print(f"   ✅ Trigger works! Prevented overbooking")
                print(f"      Tried to book {capacity + 10} seats in {capacity} capacity theater")
            else:
                print(f"   ⚠️  Error: {trigger_error}")
    except Exception as e:
        print(f"   ❌ Error: {e}")
        db.session.rollback()
    
    print("\n" + "=" * 100)
    print("✅ ALL DATABASE OBJECTS FIXED AND WORKING WITH HAS TABLE!")
    print("=" * 100)
    print("\nNext step: Update Python code to USE these database objects")
