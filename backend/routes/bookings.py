from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db, Booking, User, Show
from datetime import datetime
from sqlalchemy import text

bp = Blueprint('bookings', __name__, url_prefix='/api/bookings')

@bp.route('/', methods=['GET'])
@jwt_required()
def get_user_bookings():
    try:
        identity = get_jwt_identity()
        
        if identity['type'] != 'user':
            return jsonify({'error': 'Unauthorized'}), 403
        
        bookings = Booking.query.filter_by(User_ID=identity['id']).order_by(Booking.Booking_Date.desc()).all()
        
        return jsonify({'bookings': [booking.to_dict() for booking in bookings]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/create', methods=['POST'])
@jwt_required()
def create_booking():
    """Create a new booking using stored procedure sp_create_booking"""
    try:
        identity = get_jwt_identity()
        
        if identity['type'] != 'user':
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        # Validate user exists and is active
        user = User.query.filter_by(User_ID=identity['id'], Is_Active=True).first()
        if not user:
            return jsonify({'error': 'User does not exist or is inactive'}), 400
        
        # Validate show exists in HAS table
        check_show = text("""
            SELECT 1 FROM has 
            WHERE Theater_ID = :theater_id 
              AND Movie_ID = :movie_id
              AND Show_Date = :show_date
              AND Show_Time = :show_time
        """)
        
        show_exists = db.session.execute(
            check_show,
            {
                'theater_id': data['theater_id'],
                'movie_id': data['movie_id'],
                'show_date': data['show_date'],
                'show_time': data['show_time']
            }
        ).first()
        
        if not show_exists:
            return jsonify({'error': 'Show does not exist'}), 400
        
        # Check available seats using MySQL function fn_get_available_seats
        available_seats_query = text("""
            SELECT fn_get_available_seats(
                :theater_id, :movie_id, :show_date, :show_time
            ) AS available_seats
        """)
        
        result = db.session.execute(
            available_seats_query,
            {
                'theater_id': data['theater_id'],
                'movie_id': data['movie_id'],
                'show_date': data['show_date'],
                'show_time': data['show_time']
            }
        )
        
        available_seats = result.scalar()
        
        if available_seats is None or data['seats'] > available_seats:
            return jsonify({'error': f'Not enough seats available. Only {available_seats or 0} seats remaining'}), 400
        
        # Parse show date and time
        show_date = datetime.strptime(data['show_date'], '%Y-%m-%d').date()
        if ':' in data['show_time'] and len(data['show_time'].split(':')) == 3:
            show_time = datetime.strptime(data['show_time'], '%H:%M:%S').time()
        else:
            show_time = datetime.strptime(data['show_time'], '%H:%M').time()
        
        # Call stored procedure sp_create_booking
        base_amount = float(data['base_amount'])
        
        db.session.execute(text("""
            CALL sp_create_booking(
                :user_id, :theater_id, :movie_id, :show_date, :show_time,
                :seats, :amount,
                @booking_id, @final_amount, @discount_percent
            )
        """), {
            'user_id': identity['id'],
            'theater_id': data['theater_id'],
            'movie_id': data['movie_id'],
            'show_date': show_date,
            'show_time': show_time,
            'seats': data['seats'],
            'amount': base_amount
        })
        
        # Get output parameters from stored procedure
        result = db.session.execute(text("SELECT @booking_id, @final_amount, @discount_percent"))
        booking_id, final_amount, discount_percent = result.fetchone()
        
        db.session.commit()
        
        # Fetch the created booking
        booking = Booking.query.get(booking_id)
        
        # Calculate discount amount and loyalty points
        discount_amount = base_amount - float(final_amount)
        loyalty_points_earned = int(float(final_amount) / 10)
        
        # Get updated user loyalty points
        user = User.query.get(identity['id'])
        
        return jsonify({
            'message': 'Booking created successfully (via stored procedure)',
            'booking': booking.to_dict(),
            'final_amount': float(final_amount),
            'discount_applied': float(discount_percent),
            'discount_amount': float(discount_amount),
            'loyalty_points_earned': loyalty_points_earned,
            'total_loyalty_points': user.Loyalty_Points
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:booking_id>/cancel', methods=['POST'])
@jwt_required()
def cancel_booking(booking_id):
    """Cancel a booking using stored procedure sp_cancel_booking"""
    try:
        identity = get_jwt_identity()
        
        if identity['type'] != 'user':
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Get booking
        booking = Booking.query.get(booking_id)
        
        if not booking:
            return jsonify({'error': 'Booking not found'}), 404
        
        if booking.User_ID != identity['id']:
            return jsonify({'error': 'Unauthorized - not your booking'}), 403
        
        if booking.Status == 'CANCELLED':
            return jsonify({'error': 'Booking already cancelled'}), 400
        
        # Check if show is in the future (at least 1 hour before show time)
        from datetime import datetime, timedelta
        show_datetime = datetime.combine(booking.Show_Date, booking.Show_Time)
        if datetime.now() >= show_datetime - timedelta(hours=1):
            return jsonify({'error': 'Cannot cancel booking less than 1 hour before show'}), 400
        
        # Call stored procedure sp_cancel_booking
        db.session.execute(text("CALL sp_cancel_booking(:booking_id)"), {
            'booking_id': booking_id
        })
        
        # Refund loyalty points if payment was made
        if booking.Payment_Status == 'PAID':
            user = User.query.get(booking.User_ID)
            points_to_refund = int(float(booking.Total_amount) / 10)
            user.Loyalty_Points = max(0, user.Loyalty_Points - points_to_refund)
        
        db.session.commit()
        
        return jsonify({'message': 'Booking cancelled successfully (via stored procedure)'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:booking_id>/payment', methods=['POST'])
@jwt_required()
def update_payment(booking_id):
    try:
        identity = get_jwt_identity()
        
        if identity['type'] != 'user':
            return jsonify({'error': 'Unauthorized'}), 403
        
        booking = Booking.query.get(booking_id)
        
        if not booking or booking.User_ID != identity['id']:
            return jsonify({'error': 'Booking not found'}), 404
        
        booking.Payment_Status = 'PAID'
        db.session.commit()
        
        return jsonify({'message': 'Payment updated successfully', 'booking': booking.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
