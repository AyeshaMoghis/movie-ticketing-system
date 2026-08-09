from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Admin(db.Model):
    __tablename__ = 'Admin'
    
    Admin_ID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Name = db.Column(db.String(100), nullable=False)
    Email = db.Column(db.String(100), unique=True, nullable=False)
    Password = db.Column(db.String(255), nullable=False)
    Created_At = db.Column(db.DateTime, default=datetime.utcnow)
    Last_Login = db.Column(db.DateTime)
    Is_Active = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.Admin_ID,
            'name': self.Name,
            'email': self.Email,
            'created_at': self.Created_At.isoformat() if self.Created_At else None,
            'is_active': self.Is_Active
        }

class User(db.Model):
    __tablename__ = 'User'
    
    User_ID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Name = db.Column(db.String(100), nullable=False)
    Email = db.Column(db.String(100), unique=True, nullable=False)
    Password = db.Column(db.String(255), nullable=False)
    Phone = db.Column(db.String(20))
    Created_At = db.Column(db.DateTime, default=datetime.utcnow)
    Last_Login = db.Column(db.DateTime)
    Is_Active = db.Column(db.Boolean, default=True)
    Loyalty_Points = db.Column(db.Integer, default=0)
    
    def to_dict(self):
        return {
            'id': self.User_ID,
            'name': self.Name,
            'email': self.Email,
            'phone': self.Phone,
            'loyalty_points': self.Loyalty_Points,
            'created_at': self.Created_At.isoformat() if self.Created_At else None,
            'is_active': self.Is_Active
        }

class Theater(db.Model):
    __tablename__ = 'Theater'
    
    Theater_ID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Owner_ID = db.Column(db.Integer, db.ForeignKey('Admin.Admin_ID'), nullable=False)
    Name = db.Column(db.String(100), nullable=False)
    Location = db.Column(db.String(255), nullable=False)
    Capacity = db.Column(db.Integer, nullable=False)
    Created_At = db.Column(db.DateTime, default=datetime.utcnow)
    Updated_At = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    Is_Active = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.Theater_ID,
            'owner_id': self.Owner_ID,
            'name': self.Name,
            'location': self.Location,
            'capacity': self.Capacity,
            'created_at': self.Created_At.isoformat() if self.Created_At else None,
            'is_active': self.Is_Active
        }

class Movie(db.Model):
    __tablename__ = 'Movie'
    
    Movie_ID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    Title = db.Column(db.String(200), nullable=False)
    Genre = db.Column(db.String(50))
    Duration = db.Column(db.Integer)
    Release_Date = db.Column(db.Date)
    Rating = db.Column(db.Numeric(3, 1))
    Description = db.Column(db.Text)
    Image_URL = db.Column(db.String(500))  # Added for movie thumbnails
    Added_by = db.Column(db.Integer, db.ForeignKey('Admin.Admin_ID'))
    Created_At = db.Column(db.DateTime, default=datetime.utcnow)
    Is_Active = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.Movie_ID,
            'title': self.Title,
            'genre': self.Genre,
            'duration': self.Duration,
            'release_date': self.Release_Date.isoformat() if self.Release_Date else None,
            'rating': float(self.Rating) if self.Rating else None,
            'description': self.Description,
            'image_url': self.Image_URL,  # Added for movie thumbnails
            'added_by': self.Added_by,
            'is_active': self.Is_Active
        }

class Show(db.Model):
    __tablename__ = 'HAS'
    
    Theater_ID = db.Column(db.Integer, db.ForeignKey('Theater.Theater_ID'), primary_key=True)
    Movie_ID = db.Column(db.Integer, db.ForeignKey('Movie.Movie_ID'), primary_key=True)
    Show_Date = db.Column(db.Date, primary_key=True)
    Show_Time = db.Column(db.Time, primary_key=True)
    Ticket_Price = db.Column(db.Numeric(10, 2), nullable=False)
    Created_At = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    theater = db.relationship('Theater', backref='shows')
    movie = db.relationship('Movie', backref='shows')
    
    def to_dict(self):
        return {
            'theater_id': self.Theater_ID,
            'movie_id': self.Movie_ID,
            'show_date': self.Show_Date.isoformat() if self.Show_Date else None,
            'show_time': self.Show_Time.strftime('%H:%M:%S') if self.Show_Time else None,
            'ticket_price': float(self.Ticket_Price) if self.Ticket_Price else None,
            'theater': self.theater.to_dict() if self.theater else None,
            'movie': self.movie.to_dict() if self.movie else None
        }

class Booking(db.Model):
    __tablename__ = 'booking'
    
    ID = db.Column(db.Integer, primary_key=True, autoincrement=True)
    User_ID = db.Column(db.Integer, db.ForeignKey('User.User_ID'), nullable=False)
    Show_ID = db.Column(db.Integer, nullable=False)  # Changed from String to Integer
    Theater_ID = db.Column(db.Integer, db.ForeignKey('Theater.Theater_ID'), nullable=False)
    Movie_ID = db.Column(db.Integer, db.ForeignKey('Movie.Movie_ID'), nullable=False)
    Seats = db.Column(db.Integer, nullable=False)
    Total_amount = db.Column(db.Numeric(10, 2), nullable=False)
    Booking_Date = db.Column(db.DateTime, default=datetime.utcnow)
    Show_Date = db.Column(db.Date, nullable=False)
    Show_Time = db.Column(db.Time, nullable=False)
    Status = db.Column(db.String(20), default='CONFIRMED')
    Payment_Status = db.Column(db.String(20), default='PENDING')
    
    # Relationships
    user = db.relationship('User', backref='bookings')
    theater = db.relationship('Theater', backref='bookings')
    movie = db.relationship('Movie', backref='bookings')
    
    def to_dict(self):
        return {
            'id': self.ID,
            'user_id': self.User_ID,
            'show_id': self.Show_ID,
            'theater_id': self.Theater_ID,
            'movie_id': self.Movie_ID,
            'seats': self.Seats,
            'total_amount': float(self.Total_amount) if self.Total_amount else None,
            'booking_date': self.Booking_Date.isoformat() if self.Booking_Date else None,
            'show_date': self.Show_Date.isoformat() if self.Show_Date else None,
            'show_time': self.Show_Time.strftime('%H:%M:%S') if self.Show_Time else None,
            'status': self.Status,
            'payment_status': self.Payment_Status,
            'user': self.user.to_dict() if self.user else None,
            'theater': self.theater.to_dict() if self.theater else None,
            'movie': self.movie.to_dict() if self.movie else None
        }
