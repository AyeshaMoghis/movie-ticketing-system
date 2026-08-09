from app import create_app
from database import db, Show, Theater
from sqlalchemy import text

app = create_app()

with app.app_context():
    # Get a sample show
    show = Show.query.first()
    
    if show:
        print(f"Testing show:")
        print(f"Theater ID: {show.Theater_ID}")
        print(f"Movie ID: {show.Movie_ID}")
        print(f"Show Date: {show.Show_Date}")
        print(f"Show Time: {show.Show_Time}")
        
        # Get theater capacity
        theater = Theater.query.get(show.Theater_ID)
        print(f"\nTheater Capacity: {theater.Capacity}")
        
        # Check bookings directly
        booking_query = text("""
            SELECT IFNULL(SUM(Seats), 0) as booked_seats
            FROM Booking
            WHERE Theater_ID = :theater_id
              AND Movie_ID = :movie_id
              AND Show_Date = :show_date
              AND Show_Time = :show_time
              AND Status = 'CONFIRMED'
        """)
        
        result = db.session.execute(
            booking_query,
            {
                'theater_id': show.Theater_ID,
                'movie_id': show.Movie_ID,
                'show_date': show.Show_Date,
                'show_time': show.Show_Time
            }
        )
        
        booked_seats = result.scalar()
        print(f"Booked Seats: {booked_seats}")
        print(f"Available: {theater.Capacity - booked_seats}")
        
        # Try the function
        try:
            func_query = text("""
                SELECT fn_get_available_seats(:theater_id, :movie_id, :show_date, :show_time) as available
            """)
            
            func_result = db.session.execute(
                func_query,
                {
                    'theater_id': show.Theater_ID,
                    'movie_id': show.Movie_ID,
                    'show_date': show.Show_Date,
                    'show_time': show.Show_Time
                }
            )
            
            func_available = func_result.scalar()
            print(f"\nFunction returns: {func_available}")
        except Exception as e:
            print(f"\nFunction error: {e}")
    else:
        print("No shows found!")
