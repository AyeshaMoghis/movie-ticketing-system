from flask import Blueprint, request, jsonify
from database import db, Theater
from sqlalchemy import text

bp = Blueprint('theaters', __name__, url_prefix='/api/theaters')

@bp.route('/', methods=['GET'])
def get_theaters():
    try:
        theaters = Theater.query.filter_by(Is_Active=True).all()
        return jsonify({'theaters': [theater.to_dict() for theater in theaters]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:theater_id>', methods=['GET'])
def get_theater(theater_id):
    try:
        theater = Theater.query.get(theater_id)
        if not theater:
            return jsonify({'error': 'Theater not found'}), 404
        
        return jsonify({'theater': theater.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:theater_id>/stats', methods=['GET'])
def get_theater_stats(theater_id):
    try:
        query = text("CALL sp_get_theater_stats(:theater_id)")
        result = db.session.execute(query, {'theater_id': theater_id})
        
        row = result.fetchone()
        
        if row:
            stats = {
                'theater_id': row[0],
                'theater_name': row[1],
                'location': row[2],
                'capacity': row[3],
                'total_bookings': row[4],
                'total_seats_booked': row[5],
                'total_revenue': float(row[6]) if row[6] else 0,
                'movies_shown': row[7],
                'unique_customers': row[8],
                'average_occupancy_percentage': float(row[9]) if row[9] else 0
            }
            return jsonify({'stats': stats}), 200
        
        return jsonify({'error': 'Theater not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500
