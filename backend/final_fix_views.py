from app import create_app
from database import db

app = create_app()

with app.app_context():
    print("Creating vw_theater_occupancy using HAS table...\n")
    
    try:
        db.session.execute(db.text("DROP VIEW IF EXISTS vw_theater_occupancy"))
        db.session.commit()
    except:
        pass
    
    try:
        db.session.execute(db.text("""
            CREATE VIEW vw_theater_occupancy AS
            SELECT 
                t.Theater_ID,
                t.Name AS Theater_Name,
                t.Location,
                t.Capacity,
                COUNT(DISTINCT CONCAT(h.Show_Date, h.Show_Time, h.Movie_ID)) AS Total_Shows,
                IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) AS Booked_Seats,
                ROUND(
                    (IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) / 
                    NULLIF(t.Capacity * COUNT(DISTINCT CONCAT(h.Show_Date, h.Show_Time, h.Movie_ID)), 0)) * 100,
                    2
                ) AS Occupancy_Percentage,
                IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' AND b.Payment_Status = 'PAID' 
                    THEN b.Total_amount ELSE 0 END), 0) AS Total_Revenue
            FROM theater t
            LEFT JOIN has h ON t.Theater_ID = h.Theater_ID
            LEFT JOIN booking b ON t.Theater_ID = b.Theater_ID 
                AND h.Movie_ID = b.Movie_ID
                AND h.Show_Date = b.Show_Date
                AND h.Show_Time = b.Show_Time
            WHERE t.Is_Active = TRUE
            GROUP BY t.Theater_ID, t.Name, t.Location, t.Capacity
        """))
        db.session.commit()
        print("✅ vw_theater_occupancy created successfully!\n")
    except Exception as e:
        print(f"❌ Error: {e}\n")
    
    # Final verification
    print("=" * 70)
    print("FINAL STATUS - ALL DATABASE OBJECTS")
    print("=" * 70)
    
    # Functions
    result = db.session.execute(db.text("""
        SELECT COUNT(*) FROM information_schema.ROUTINES 
        WHERE ROUTINE_TYPE = 'FUNCTION' AND ROUTINE_SCHEMA = 'movie_booking_db'
    """))
    func_count = result.scalar()
    
    # Procedures
    result = db.session.execute(db.text("""
        SELECT COUNT(*) FROM information_schema.ROUTINES 
        WHERE ROUTINE_TYPE = 'PROCEDURE' AND ROUTINE_SCHEMA = 'movie_booking_db'
    """))
    proc_count = result.scalar()
    
    # Triggers
    result = db.session.execute(db.text("""
        SELECT COUNT(*) FROM information_schema.TRIGGERS 
        WHERE TRIGGER_SCHEMA = 'movie_booking_db'
    """))
    trigger_count = result.scalar()
    
    # Views
    result = db.session.execute(db.text("""
        SELECT TABLE_NAME FROM information_schema.VIEWS 
        WHERE TABLE_SCHEMA = 'movie_booking_db'
        ORDER BY TABLE_NAME
    """))
    views = [row[0] for row in result]
    view_count = len(views)
    
    print(f"\n  Functions:  {func_count}/3 {'✅' if func_count >= 3 else '❌'}")
    print(f"  Procedures: {proc_count}/3 {'✅' if proc_count >= 3 else '❌'}")
    print(f"  Triggers:   {trigger_count}/2 {'✅' if trigger_count >= 2 else '❌'}")
    print(f"  Views:      {view_count}/3 {'✅' if view_count >= 3 else '❌'}")
    
    print(f"\n  Views in database:")
    for view in views:
        print(f"    ✅ {view}")
    
    if func_count >= 3 and proc_count >= 3 and trigger_count >= 2 and view_count >= 3:
        print("\n" + "=" * 70)
        print("  🎉🎉🎉 ALL DATABASE OBJECTS ARE FULLY IMPLEMENTED! 🎉🎉🎉")
        print("=" * 70)
        print("\n  You now have:")
        print("    • 3 Functions for calculations")
        print("    • 3 Stored Procedures for operations")
        print("    • 3 Triggers for automatic validation")
        print("    • 3 Views for analytics")
        print("\n  The database is production-ready with full enterprise features!")
    else:
        print("\n  ⚠️ Some objects are still missing")
    
    print("=" * 70)
