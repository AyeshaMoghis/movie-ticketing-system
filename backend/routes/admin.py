from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from database import db, Movie, Show, Theater, Admin
from datetime import datetime
from validators import (
    require_fields, sanitize_string, validate_rating, 
    validate_positive_integer, validate_image_data
)
import base64
import os
import uuid
import imghdr

bp = Blueprint('admin', __name__, url_prefix='/api/admin')

def save_base64_image(base64_string):
    """Save base64 image to static folder and return the URL path"""
    try:
        # Validate image data
        is_valid, error_msg = validate_image_data(base64_string)
        if not is_valid:
            current_app.logger.error(f"Image validation failed: {error_msg}")
            return None
        
        # Extract the actual base64 data (remove data:image/...;base64, prefix if present)
        if ',' in base64_string:
            header, base64_data = base64_string.split(',', 1)
            # Extract image format from header
            image_format = header.split('/')[1].split(';')[0]
        else:
            base64_data = base64_string
            image_format = 'jpg'
        
        # Decode base64
        image_data = base64.b64decode(base64_data)
        
        # Verify it's actually an image
        detected_format = imghdr.what(None, h=image_data)
        if not detected_format:
            current_app.logger.error("Uploaded file is not a valid image")
            return None
        
        # Use detected format or fallback to header format
        extension = detected_format if detected_format else image_format
        
        # Generate unique filename
        filename = f"{uuid.uuid4()}.{extension}"
        
        # Create static/movie_images directory if it doesn't exist
        static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'static', 'movie_images')
        os.makedirs(static_dir, exist_ok=True)
        
        # Save the file
        filepath = os.path.join(static_dir, filename)
        with open(filepath, 'wb') as f:
            f.write(image_data)
        
        current_app.logger.info(f"Image saved successfully: {filename}")
        
        # Return the URL path
        return f"/static/movie_images/{filename}"
    except Exception as e:
        current_app.logger.error(f"Error saving image: {str(e)}", exc_info=True)
        return None

def require_admin():
    """Verify that the current user is an admin"""
    try:
        identity = get_jwt_identity()
        if not identity or identity.get('type') != 'admin':
            return False
        return identity.get('id')
    except Exception as e:
        current_app.logger.error(f"Error in admin verification: {str(e)}")
        return False

@bp.route('/movies', methods=['POST'])
@jwt_required()
@require_fields('title')
def create_movie():
    try:
        admin_id = require_admin()
        if not admin_id:
            return jsonify({'error': 'Unauthorized access'}), 403
        
        data = request.get_json()
        
        # Sanitize and validate inputs
        title = sanitize_string(data['title'], max_length=200)
        if not title:
            return jsonify({'error': 'Title is required and cannot be empty'}), 400
        
        genre = sanitize_string(data.get('genre'), max_length=50)
        description = sanitize_string(data.get('description'), max_length=5000)
        
        # Validate duration
        duration = data.get('duration')
        if duration:
            is_valid, error_msg = validate_positive_integer(duration, "Duration")
            if not is_valid:
                return jsonify({'error': error_msg}), 400
        
        # Validate rating
        rating = data.get('rating')
        if rating and not validate_rating(rating):
            return jsonify({'error': 'Rating must be between 0 and 10'}), 400
        
        # Handle image upload if provided
        image_url = None
        if data.get('image_data'):
            image_url = save_base64_image(data['image_data'])
            if not image_url:
                return jsonify({'error': 'Failed to save image. Please check the image format and size'}), 400
        
        # Parse release date
        release_date = None
        if data.get('release_date'):
            try:
                release_date = datetime.strptime(data['release_date'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
        
        movie = Movie(
            Title=title,
            Genre=genre,
            Duration=duration,
            Release_Date=release_date,
            Rating=rating,
            Description=description,
            Image_URL=image_url,
            Added_by=admin_id
        )
        
        db.session.add(movie)
        db.session.commit()
        
        current_app.logger.info(f"Movie created: {title} by admin {admin_id}")
        
        return jsonify({'message': 'Movie created successfully', 'movie': movie.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error creating movie: {str(e)}", exc_info=True)
        return jsonify({'error': 'Failed to create movie', 'details': str(e)}), 500

@bp.route('/movies/<int:movie_id>', methods=['PUT'])
@jwt_required()
def update_movie(movie_id):
    try:
        admin_id = require_admin()
        if not admin_id:
            return jsonify({'error': 'Unauthorized access'}), 403
        
        movie = Movie.query.get(movie_id)
        if not movie:
            return jsonify({'error': 'Movie not found'}), 404
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update fields with validation
        if 'title' in data:
            title = sanitize_string(data['title'], max_length=200)
            if not title:
                return jsonify({'error': 'Title cannot be empty'}), 400
            movie.Title = title
            
        if 'genre' in data:
            movie.Genre = sanitize_string(data['genre'], max_length=50)
            
        if 'duration' in data:
            is_valid, error_msg = validate_positive_integer(data['duration'], "Duration")
            if not is_valid:
                return jsonify({'error': error_msg}), 400
            movie.Duration = data['duration']
            
        if 'release_date' in data:
            try:
                movie.Release_Date = datetime.strptime(data['release_date'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Invalid date format. Use YYYY-MM-DD'}), 400
                
        if 'rating' in data:
            if not validate_rating(data['rating']):
                return jsonify({'error': 'Rating must be between 0 and 10'}), 400
            movie.Rating = data['rating']
            
        if 'description' in data:
            movie.Description = sanitize_string(data['description'], max_length=5000)
            
        # Handle image update only if new image data is provided and not null
        if 'image_data' in data and data['image_data']:
            # Handle new image upload
            image_url = save_base64_image(data['image_data'])
            if image_url:
                # Delete old image file if it exists and is a local file
                if movie.Image_URL and movie.Image_URL.startswith('/static/'):
                    try:
                        old_filepath = os.path.join(os.path.dirname(os.path.dirname(__file__)), movie.Image_URL.lstrip('/'))
                        if os.path.exists(old_filepath):
                            os.remove(old_filepath)
                            current_app.logger.info(f"Deleted old image: {old_filepath}")
                    except Exception as e:
                        current_app.logger.warning(f"Could not delete old image: {str(e)}")
                movie.Image_URL = image_url
            else:
                return jsonify({'error': 'Failed to save new image'}), 400
        
        db.session.commit()
        
        current_app.logger.info(f"Movie updated: {movie.Title} (ID: {movie_id}) by admin {admin_id}")
        
        return jsonify({'message': 'Movie updated successfully', 'movie': movie.to_dict()}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error updating movie {movie_id}: {str(e)}", exc_info=True)
        return jsonify({'error': 'Failed to update movie', 'details': str(e)}), 500

@bp.route('/movies/<int:movie_id>', methods=['DELETE'])
@jwt_required()
def delete_movie(movie_id):
    try:
        admin_id = require_admin()
        if not admin_id:
            return jsonify({'error': 'Unauthorized access'}), 403
        
        movie = Movie.query.get(movie_id)
        if not movie:
            return jsonify({'error': 'Movie not found'}), 404
        
        movie_title = movie.Title
        movie.Is_Active = False
        db.session.commit()
        
        current_app.logger.info(f"Movie soft-deleted: {movie_title} (ID: {movie_id}) by admin {admin_id}")
        
        return jsonify({'message': 'Movie deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error deleting movie {movie_id}: {str(e)}", exc_info=True)
        return jsonify({'error': 'Failed to delete movie'}), 500

@bp.route('/shows', methods=['POST'])
@jwt_required()
def create_show():
    try:
        admin_id = require_admin()
        if not admin_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        # Check if theater belongs to admin
        theater = Theater.query.get(data['theater_id'])
        if not theater or theater.Owner_ID != admin_id:
            return jsonify({'error': 'Unauthorized - Theater not owned by admin'}), 403
        
        # Parse time - handle both HH:MM and HH:MM:SS formats
        time_str = data['show_time']
        try:
            show_time = datetime.strptime(time_str, '%H:%M:%S').time()
        except ValueError:
            show_time = datetime.strptime(time_str, '%H:%M').time()
        
        show = Show(
            Theater_ID=data['theater_id'],
            Movie_ID=data['movie_id'],
            Show_Date=datetime.strptime(data['show_date'], '%Y-%m-%d').date(),
            Show_Time=show_time,
            Ticket_Price=data['ticket_price']
        )
        
        db.session.add(show)
        db.session.commit()
        
        return jsonify({'message': 'Show created successfully', 'show': show.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/shows', methods=['DELETE'])
@jwt_required()
def delete_show():
    try:
        admin_id = require_admin()
        if not admin_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        data = request.get_json()
        
        # Parse time - handle both HH:MM and HH:MM:SS formats
        time_str = data['show_time']
        try:
            show_time = datetime.strptime(time_str, '%H:%M:%S').time()
        except ValueError:
            show_time = datetime.strptime(time_str, '%H:%M').time()
        
        show = Show.query.filter_by(
            Theater_ID=data['theater_id'],
            Movie_ID=data['movie_id'],
            Show_Date=datetime.strptime(data['show_date'], '%Y-%m-%d').date(),
            Show_Time=show_time
        ).first()
        
        if not show:
            return jsonify({'error': 'Show not found'}), 404
        
        # Check if theater belongs to admin
        theater = Theater.query.get(show.Theater_ID)
        if not theater or theater.Owner_ID != admin_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        db.session.delete(show)
        db.session.commit()
        
        return jsonify({'message': 'Show deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/theaters', methods=['GET'])
@jwt_required()
def get_admin_theaters():
    try:
        admin_id = require_admin()
        if not admin_id:
            return jsonify({'error': 'Unauthorized'}), 403
        
        theaters = Theater.query.filter_by(Owner_ID=admin_id, Is_Active=True).all()
        
        return jsonify({'theaters': [theater.to_dict() for theater in theaters]}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
