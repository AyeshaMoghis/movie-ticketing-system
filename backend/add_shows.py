from app import create_app
from database import db, Movie, Theater, Show, Booking
from datetime import datetime, timedelta
from sqlalchemy import text

app = create_app()

with app.app_context():
    # Get all active movies and theaters
    movies = Movie.query.filter_by(Is_Active=True).all()
    theaters = Theater.query.filter_by(Is_Active=True).all()
    
    print(f"Found {len(movies)} movies and {len(theaters)} theaters")
    
    # Clear existing bookings and shows first
    db.session.execute(text("SET FOREIGN_KEY_CHECKS=0"))
    Booking.query.delete()
    Show.query.delete()
    db.session.execute(text("SET FOREIGN_KEY_CHECKS=1"))
    db.session.commit()
    print("Cleared existing bookings and shows")
    
    # Define show times for different slots
    show_times = [
        '09:00:00',  # Morning show
        '12:30:00',  # Afternoon matinee
        '16:00:00',  # Evening show
        '19:30:00',  # Prime time
        '22:00:00'   # Night show
    ]
    
    # Define ticket prices based on time slot
    price_map = {
        '09:00:00': 150.00,
        '12:30:00': 180.00,
        '16:00:00': 200.00,
        '19:30:00': 250.00,
        '22:00:00': 220.00
    }
    
    shows_added = 0
    
    # Add shows for each movie at different theaters
    for idx, movie in enumerate(movies):
        print(f"\nAdding shows for: {movie.Title}")
        
        # Rotate theaters for each movie so all theaters get shows
        # Movie 0,3 -> theaters 0,1,2
        # Movie 1,4 -> theaters 1,2,0
        # Movie 2   -> theaters 2,0,1
        start_theater = idx % len(theaters)
        
        for i in range(len(theaters)):
            theater = theaters[(start_theater + i) % len(theaters)]
            print(f"  At theater: {theater.Name}")
            
            # Add shows for next 7 days
            for day_offset in range(7):
                show_date = datetime.now().date() + timedelta(days=day_offset)
                
                # Add 3 shows per day (morning, prime time, night)
                selected_times = [show_times[0], show_times[3], show_times[4]]
                
                for show_time_str in selected_times:
                    show = Show(
                        Theater_ID=theater.Theater_ID,
                        Movie_ID=movie.Movie_ID,
                        Show_Date=show_date,
                        Show_Time=datetime.strptime(show_time_str, '%H:%M:%S').time(),
                        Ticket_Price=price_map[show_time_str]
                    )
                    db.session.add(show)
                    shows_added += 1
    
    # Commit all shows
    db.session.commit()
    print(f"\n✅ Successfully added {shows_added} shows!")
    
    # Print summary
    print("\nSummary by Theater:")
    for theater in theaters:
        show_count = Show.query.filter_by(Theater_ID=theater.Theater_ID).count()
        print(f"  {theater.Name}: {show_count} shows")
