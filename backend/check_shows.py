from app import create_app
from database import db, Show, Theater, Movie, Booking
from sqlalchemy import func

app = create_app()

with app.app_context():
    # Get a sample of shows
    shows = Show.query.limit(10).all()
    
    print("Sample Shows:")
    print("-" * 80)
    for show in shows:
        movie = Movie.query.get(show.Movie_ID)
        theater = Theater.query.get(show.Theater_ID)
        
        # Count bookings for this show
        total_booked = db.session.query(func.sum(Booking.Number_of_Seats)).filter(
            Booking.Theater_ID == show.Theater_ID,
            Booking.Movie_ID == show.Movie_ID,
            Booking.Show_Date == show.Show_Date,
            Booking.Show_Time == show.Show_Time
        ).scalar() or 0
        
        available = theater.Capacity - total_booked
        
        print(f"\nMovie: {movie.Title}")
        print(f"Theater: {theater.Name} (Capacity: {theater.Capacity})")
        print(f"Date: {show.Show_Date}, Time: {show.Show_Time}")
        print(f"Booked Seats: {total_booked}")
        print(f"Available Seats: {available}")
        print(f"Status: {'SOLD OUT' if available <= 0 else 'Available'}")
        print("-" * 80)
    
    # Check total bookings
    total_bookings = Booking.query.count()
    print(f"\n\nTotal Bookings in Database: {total_bookings}")
