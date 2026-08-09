from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db, Movie, Show, Theater
from datetime import datetime
from sqlalchemy import text

bp = Blueprint('movies', __name__, url_prefix='/api/movies')

@bp.route('/', methods=['GET'])
def get_movies():
    try:
        movies = Movie.query.filter_by(Is_Active=True).all()
        return jsonify({'movies': [movie.to_dict() for movie in movies]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:movie_id>', methods=['GET'])
def get_movie(movie_id):
    try:
        movie = Movie.query.get(movie_id)
        if not movie:
            return jsonify({'error': 'Movie not found'}), 404
        
        return jsonify({'movie': movie.to_dict()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/<int:movie_id>/shows', methods=['GET'])
def get_movie_shows(movie_id):
    """Get shows for a movie using MySQL function fn_get_available_seats"""
    try:
        # Get query parameters
        show_date = request.args.get('date')
        
        query = Show.query.filter_by(Movie_ID=movie_id)
        
        if show_date:
            query = query.filter_by(Show_Date=show_date)
        
        shows = query.all()
        
        # Get available seats for each show using MySQL function
        result = []
        for show in shows:
            show_dict = show.to_dict()
            
            # Use MySQL function fn_get_available_seats instead of manual calculation
            available_seats_query = text("""
                SELECT fn_get_available_seats(
                    :theater_id, :movie_id, :show_date, :show_time
                ) AS available_seats
            """)
            
            seats_result = db.session.execute(
                available_seats_query,
                {
                    'theater_id': show.Theater_ID,
                    'movie_id': show.Movie_ID,
                    'show_date': show.Show_Date,
                    'show_time': show.Show_Time
                }
            )
            
            available_seats = seats_result.scalar() or 0
            show_dict['available_seats'] = available_seats
            
            result.append(show_dict)
        
        return jsonify({'shows': result}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/popular', methods=['GET'])
def get_popular_movies():
    try:
        # Query the view
        query = text("SELECT * FROM vw_popular_movies LIMIT 10")
        result = db.session.execute(query)
        
        movies = []
        for row in result:
            movies.append({
                'movie_id': row[0],
                'title': row[1],
                'genre': row[2],
                'duration': row[3],
                'rating': float(row[4]) if row[4] else None,
                'release_date': row[5].isoformat() if row[5] else None,
                'total_bookings': row[6],
                'total_seats_sold': row[7],
                'total_revenue': float(row[8]) if row[8] else 0,
                'average_user_rating': float(row[9]) if row[9] else None,
                'total_watchers': row[10]
            })
        
        return jsonify({'movies': movies}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
