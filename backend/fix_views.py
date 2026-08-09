from app import create_app
from database import db

app = create_app()

with app.app_context():
    print("Creating missing views...\n")
    
    # Drop existing if any
    try:
        db.session.execute(db.text("DROP VIEW IF EXISTS vw_theater_occupancy"))
        db.session.execute(db.text("DROP VIEW IF EXISTS vw_user_activity"))
        db.session.commit()
        print("✅ Dropped existing views\n")
    except:
        pass
    
    # Create vw_theater_occupancy
    print("Creating vw_theater_occupancy...")
    try:
        db.session.execute(db.text("""
            CREATE VIEW vw_theater_occupancy AS
            SELECT 
                t.Theater_ID,
                t.Name AS Theater_Name,
                t.Location,
                t.Capacity,
                COUNT(DISTINCT CONCAT(s.Show_Date, s.Show_Time, s.Movie_ID)) AS Total_Shows,
                IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) AS Booked_Seats,
                ROUND(
                    (IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' THEN b.Seats ELSE 0 END), 0) / 
                    NULLIF(t.Capacity * COUNT(DISTINCT CONCAT(s.Show_Date, s.Show_Time, s.Movie_ID)), 0)) * 100,
                    2
                ) AS Occupancy_Percentage,
                IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' AND b.Payment_Status = 'PAID' 
                    THEN b.Total_amount ELSE 0 END), 0) AS Total_Revenue
            FROM Theater t
            LEFT JOIN `Show` s ON t.Theater_ID = s.Theater_ID
            LEFT JOIN Booking b ON t.Theater_ID = b.Theater_ID 
                AND s.Movie_ID = b.Movie_ID
                AND s.Show_Date = b.Show_Date
                AND s.Show_Time = b.Show_Time
            WHERE t.Is_Active = TRUE
            GROUP BY t.Theater_ID, t.Name, t.Location, t.Capacity
        """))
        db.session.commit()
        print("✅ vw_theater_occupancy created\n")
    except Exception as e:
        print(f"❌ Error: {e}\n")
    
    # Create vw_user_activity
    print("Creating vw_user_activity...")
    try:
        db.session.execute(db.text("""
            CREATE VIEW vw_user_activity AS
            SELECT 
                u.User_ID,
                u.Name,
                u.Email,
                u.Loyalty_Points,
                (SELECT COUNT(*) FROM Booking WHERE User_ID = u.User_ID AND Status = 'CONFIRMED') AS Total_Bookings,
                IFNULL(SUM(CASE WHEN b.Status = 'CONFIRMED' AND b.Payment_Status = 'PAID' 
                    THEN b.Total_amount ELSE 0 END), 0) AS Total_Spent,
                MAX(b.Booking_Date) AS Last_Booking_Date,
                CASE
                    WHEN u.Loyalty_Points >= 200 THEN 'Platinum'
                    WHEN u.Loyalty_Points >= 100 THEN 'Gold'
                    WHEN u.Loyalty_Points >= 50 THEN 'Silver'
                    ELSE 'Bronze'
                END AS Loyalty_Tier
            FROM User u
            LEFT JOIN Booking b ON u.User_ID = b.User_ID
            WHERE u.Is_Active = TRUE
            GROUP BY u.User_ID, u.Name, u.Email, u.Loyalty_Points
        """))
        db.session.commit()
        print("✅ vw_user_activity created\n")
    except Exception as e:
        print(f"❌ Error: {e}\n")
    
    # Verify
    print("=" * 70)
    print("VERIFICATION")
    print("=" * 70)
    result = db.session.execute(db.text("""
        SELECT TABLE_NAME FROM information_schema.VIEWS 
        WHERE TABLE_SCHEMA = 'movie_booking_db'
        ORDER BY TABLE_NAME
    """))
    
    views = [row[0] for row in result]
    print(f"\nTotal views: {len(views)}/3")
    for view in views:
        print(f"  ✅ {view}")
    
    if len(views) == 3:
        print("\n🎉 ALL VIEWS CREATED SUCCESSFULLY! 🎉")
