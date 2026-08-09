from app import create_app
from database import db
from sqlalchemy import text

app = create_app()

with app.app_context():
    print("=" * 70)
    print("CHECKING DATABASE OBJECTS STATUS")
    print("=" * 70)
    
    # Check Functions
    print("\n📊 FUNCTIONS:")
    print("-" * 70)
    try:
        result = db.session.execute(text("""
            SELECT ROUTINE_NAME 
            FROM information_schema.ROUTINES 
            WHERE ROUTINE_TYPE = 'FUNCTION' 
            AND ROUTINE_SCHEMA = 'movie_booking_db'
        """))
        functions = [row[0] for row in result]
        if functions:
            for func in functions:
                print(f"  ✅ {func}")
        else:
            print("  ❌ No functions found")
    except Exception as e:
        print(f"  ❌ Error checking functions: {e}")
    
    # Check Procedures
    print("\n⚙️ STORED PROCEDURES:")
    print("-" * 70)
    try:
        result = db.session.execute(text("""
            SELECT ROUTINE_NAME 
            FROM information_schema.ROUTINES 
            WHERE ROUTINE_TYPE = 'PROCEDURE' 
            AND ROUTINE_SCHEMA = 'movie_booking_db'
        """))
        procedures = [row[0] for row in result]
        if procedures:
            for proc in procedures:
                print(f"  ✅ {proc}")
        else:
            print("  ❌ No procedures found")
    except Exception as e:
        print(f"  ❌ Error checking procedures: {e}")
    
    # Check Triggers
    print("\n🔔 TRIGGERS:")
    print("-" * 70)
    try:
        result = db.session.execute(text("""
            SELECT TRIGGER_NAME, EVENT_MANIPULATION, EVENT_OBJECT_TABLE
            FROM information_schema.TRIGGERS 
            WHERE TRIGGER_SCHEMA = 'movie_booking_db'
        """))
        triggers = list(result)
        if triggers:
            for trigger in triggers:
                print(f"  ✅ {trigger[0]} ({trigger[1]} on {trigger[2]})")
        else:
            print("  ❌ No triggers found")
    except Exception as e:
        print(f"  ❌ Error checking triggers: {e}")
    
    # Check Views
    print("\n👁️ VIEWS:")
    print("-" * 70)
    try:
        result = db.session.execute(text("""
            SELECT TABLE_NAME 
            FROM information_schema.VIEWS 
            WHERE TABLE_SCHEMA = 'movie_booking_db'
        """))
        views = [row[0] for row in result]
        if views:
            for view in views:
                print(f"  ✅ {view}")
        else:
            print("  ❌ No views found")
    except Exception as e:
        print(f"  ❌ Error checking views: {e}")
    
    # Test Functions if they exist
    print("\n🧪 TESTING FUNCTIONS:")
    print("-" * 70)
    
    # Test fn_get_available_seats
    try:
        result = db.session.execute(text("""
            SELECT fn_get_available_seats(1, 3, '2025-11-13', '09:00:00') as available_seats
        """))
        seats = result.scalar()
        print(f"  ✅ fn_get_available_seats(1, 3, '2025-11-13', '09:00') = {seats} seats")
    except Exception as e:
        print(f"  ❌ fn_get_available_seats: {str(e)[:100]}")
    
    # Test fn_calculate_loyalty_discount
    try:
        result = db.session.execute(text("""
            SELECT fn_calculate_loyalty_discount(2, 250.00) as discounted_amount
        """))
        amount = result.scalar()
        print(f"  ✅ fn_calculate_loyalty_discount(user_2, ₹250) = ₹{amount}")
    except Exception as e:
        print(f"  ❌ fn_calculate_loyalty_discount: {str(e)[:100]}")
    
    # Test fn_get_user_booking_count
    try:
        result = db.session.execute(text("""
            SELECT fn_get_user_booking_count(2) as booking_count
        """))
        count = result.scalar()
        print(f"  ✅ fn_get_user_booking_count(user_2) = {count} bookings")
    except Exception as e:
        print(f"  ❌ fn_get_user_booking_count: {str(e)[:100]}")
    
    # Test Views
    print("\n🧪 TESTING VIEWS:")
    print("-" * 70)
    
    # Test vw_popular_movies
    try:
        result = db.session.execute(text("""
            SELECT Movie_ID, Title, Total_Bookings, Total_Revenue 
            FROM vw_popular_movies 
            LIMIT 3
        """))
        movies = list(result)
        if movies:
            print(f"  ✅ vw_popular_movies: Found {len(movies)} movies")
            for movie in movies:
                print(f"     • {movie[1]}: {movie[2]} bookings, ₹{movie[3]} revenue")
        else:
            print(f"  ✅ vw_popular_movies: View exists but no data yet")
    except Exception as e:
        print(f"  ❌ vw_popular_movies: {str(e)[:100]}")
    
    # Test vw_theater_occupancy
    try:
        result = db.session.execute(text("""
            SELECT Theater_Name, Total_Shows, Occupancy_Percentage 
            FROM vw_theater_occupancy
        """))
        theaters = list(result)
        if theaters:
            print(f"  ✅ vw_theater_occupancy: Found {len(theaters)} theaters")
            for theater in theaters:
                print(f"     • {theater[0]}: {theater[1]} shows, {theater[2]}% occupancy")
        else:
            print(f"  ✅ vw_theater_occupancy: View exists but no data yet")
    except Exception as e:
        print(f"  ❌ vw_theater_occupancy: {str(e)[:100]}")
    
    # Test vw_user_activity
    try:
        result = db.session.execute(text("""
            SELECT Name, Total_Bookings, Loyalty_Tier, Total_Spent
            FROM vw_user_activity
            LIMIT 3
        """))
        users = list(result)
        if users:
            print(f"  ✅ vw_user_activity: Found {len(users)} users")
            for user in users:
                print(f"     • {user[0]}: {user[1]} bookings, {user[2]} tier, ₹{user[3]} spent")
        else:
            print(f"  ✅ vw_user_activity: View exists but no data yet")
    except Exception as e:
        print(f"  ❌ vw_user_activity: {str(e)[:100]}")
    
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    # Summary count
    try:
        func_count = db.session.execute(text("""
            SELECT COUNT(*) FROM information_schema.ROUTINES 
            WHERE ROUTINE_TYPE = 'FUNCTION' AND ROUTINE_SCHEMA = 'movie_booking_db'
        """)).scalar()
        
        proc_count = db.session.execute(text("""
            SELECT COUNT(*) FROM information_schema.ROUTINES 
            WHERE ROUTINE_TYPE = 'PROCEDURE' AND ROUTINE_SCHEMA = 'movie_booking_db'
        """)).scalar()
        
        trigger_count = db.session.execute(text("""
            SELECT COUNT(*) FROM information_schema.TRIGGERS 
            WHERE TRIGGER_SCHEMA = 'movie_booking_db'
        """)).scalar()
        
        view_count = db.session.execute(text("""
            SELECT COUNT(*) FROM information_schema.VIEWS 
            WHERE TABLE_SCHEMA = 'movie_booking_db'
        """)).scalar()
        
        print(f"\n  Functions:  {func_count}/3 {'✅' if func_count == 3 else '❌'}")
        print(f"  Procedures: {proc_count}/3 {'✅' if proc_count == 3 else '❌'}")
        print(f"  Triggers:   {trigger_count}/2 {'✅' if trigger_count == 2 else '❌'}")
        print(f"  Views:      {view_count}/3 {'✅' if view_count == 3 else '❌'}")
        
        if func_count == 3 and proc_count == 3 and trigger_count == 2 and view_count == 3:
            print("\n  🎉 ALL DATABASE OBJECTS ARE IMPLEMENTED! 🎉")
        else:
            print("\n  ⚠️  Some database objects are missing.")
            print("  📄 Run 'setup_database_objects.sql' in MySQL Workbench to create them.")
    except Exception as e:
        print(f"\nError getting summary: {e}")
    
    print("=" * 70)
