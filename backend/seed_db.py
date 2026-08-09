import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from database import db, Admin, User, Theater, Movie, Show
import bcrypt
from datetime import datetime, date, time, timedelta

app = create_app()

def seed_database():
    with app.app_context():
        print("🗑️  Clearing existing data...")
        # Delete data in reverse order of dependencies
        from sqlalchemy import text
        db.session.execute(text("SET FOREIGN_KEY_CHECKS=0"))
        
        try:
            # Clear data from all tables
            db.session.execute(text("DELETE FROM BOOKS"))
            db.session.execute(text("DELETE FROM WATCHES"))
            db.session.execute(text("DELETE FROM OWNS"))
            db.session.execute(text("DELETE FROM Booking_Audit"))
            db.session.execute(text("DELETE FROM Booking"))
            db.session.execute(text("DELETE FROM HAS"))
            db.session.execute(text("DELETE FROM Movie"))
            db.session.execute(text("DELETE FROM Theater"))
            db.session.execute(text("DELETE FROM User"))
            db.session.execute(text("DELETE FROM Admin"))
            db.session.commit()
            print("✅ Data cleared successfully")
        except Exception as e:
            print(f"Note: {e}")
            db.session.rollback()
        finally:
            db.session.execute(text("SET FOREIGN_KEY_CHECKS=1"))
        
        print("📊 Tables already exist from schema.sql...")
        
        print("👤 Creating hardcoded ADMIN account...")
        # Hash the password for ADMIN
        admin_password = bcrypt.hashpw('ADMIN123'.encode('utf-8'), bcrypt.gensalt())
        
        admin = Admin(
            Name='System Administrator',
            Email='ADMIN',
            Password=admin_password.decode('utf-8')
        )
        db.session.add(admin)
        db.session.flush()  # Get the admin ID
        
        print("🏢 Creating sample theaters...")
        theaters = [
            Theater(
                Owner_ID=admin.Admin_ID,
                Name='Cineplex Downtown',
                Location='123 Main Street, Downtown',
                Capacity=200
            ),
            Theater(
                Owner_ID=admin.Admin_ID,
                Name='MovieMax Mall',
                Location='456 Shopping Mall, Westside',
                Capacity=150
            ),
            Theater(
                Owner_ID=admin.Admin_ID,
                Name='StarScreen Theater',
                Location='789 Entertainment Blvd, Eastside',
                Capacity=180
            )
        ]
        
        for theater in theaters:
            db.session.add(theater)
        
        db.session.flush()
        
        print("🎬 Creating sample movies...")
        movies = [
            Movie(
                Title='The Last Horizon',
                Genre='Sci-Fi',
                Duration=145,
                Release_Date=date(2025, 10, 15),
                Rating=8.5,
                Description='An epic journey through space and time as humanity searches for a new home.',
                Added_by=admin.Admin_ID
            ),
            Movie(
                Title='Mystery at Midnight',
                Genre='Thriller',
                Duration=120,
                Release_Date=date(2025, 10, 20),
                Rating=7.8,
                Description='A detective races against time to solve a series of mysterious disappearances.',
                Added_by=admin.Admin_ID
            ),
            Movie(
                Title='Love in Paris',
                Genre='Romance',
                Duration=110,
                Release_Date=date(2025, 9, 5),
                Rating=7.2,
                Description='A beautiful love story set against the backdrop of the City of Lights.',
                Added_by=admin.Admin_ID
            ),
            Movie(
                Title='Action Hero 5',
                Genre='Action',
                Duration=135,
                Release_Date=date(2025, 11, 1),
                Rating=8.0,
                Description='The ultimate action-packed adventure with non-stop thrills.',
                Added_by=admin.Admin_ID
            ),
            Movie(
                Title='Comedy Nights',
                Genre='Comedy',
                Duration=95,
                Release_Date=date(2025, 10, 10),
                Rating=7.5,
                Description='A hilarious comedy that will keep you laughing from start to finish.',
                Added_by=admin.Admin_ID
            )
        ]
        
        for movie in movies:
            db.session.add(movie)
        
        db.session.flush()
        
        print("📅 Creating sample shows...")
        today = date.today()
        show_times = [time(10, 0), time(13, 30), time(17, 0), time(20, 30)]
        
        shows = []
        for i, theater in enumerate(theaters):
            for j, movie in enumerate(movies):
                # Add shows for today and next 7 days
                for day_offset in range(7):
                    show_date = today + timedelta(days=day_offset)
                    for show_time in show_times[:2]:  # 2 shows per day
                        show = Show(
                            Theater_ID=theater.Theater_ID,
                            Movie_ID=movie.Movie_ID,
                            Show_Date=show_date,
                            Show_Time=show_time,
                            Ticket_Price=250.00 + (i * 50)  # Different prices for different theaters
                        )
                        shows.append(show)
                        db.session.add(show)
        
        print("👥 Creating sample users...")
        # Create some test users
        user_password = bcrypt.hashpw('password123'.encode('utf-8'), bcrypt.gensalt())
        
        users = [
            User(
                Name='John Doe',
                Email='john@example.com',
                Password=user_password.decode('utf-8'),
                Phone='1234567890',
                Loyalty_Points=50
            ),
            User(
                Name='Jane Smith',
                Email='jane@example.com',
                Password=user_password.decode('utf-8'),
                Phone='0987654321',
                Loyalty_Points=120
            ),
            User(
                Name='Bob Wilson',
                Email='bob@example.com',
                Password=user_password.decode('utf-8'),
                Phone='5555555555',
                Loyalty_Points=0
            )
        ]
        
        for user in users:
            db.session.add(user)
        
        db.session.commit()
        
        print("✅ Database seeded successfully!")
        print("\n" + "="*60)
        print("📋 SEEDED DATA SUMMARY:")
        print("="*60)
        print(f"✓ Admin Account: Email='ADMIN', Password='ADMIN123'")
        print(f"✓ Theaters: {len(theaters)}")
        print(f"✓ Movies: {len(movies)}")
        print(f"✓ Shows: {len(shows)}")
        print(f"✓ Sample Users: {len(users)} (all with password: 'password123')")
        print("\n📧 Sample User Accounts:")
        for user in users:
            print(f"   - {user.Email} / password123")
        print("="*60)
        print("\n🚀 You can now:")
        print("   1. Login as ADMIN with credentials: ADMIN / ADMIN123")
        print("   2. Login as any sample user with their email / password123")
        print("   3. Browse movies and book tickets!")
        print("="*60)

if __name__ == '__main__':
    seed_database()
