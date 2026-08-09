from flask import Flask, send_from_directory, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from config import Config
from database import db
from routes import auth, movies, bookings, admin, theaters
import os
import logging
from logging.handlers import RotatingFileHandler

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Validate configuration
    Config.validate()
    
    # Setup logging
    setup_logging(app)
    
    # Initialize extensions with CORS configured to allow Authorization header
    CORS(app, resources={
        r"/api/*": {
            "origins": "*", 
            "allow_headers": ["Content-Type", "Authorization"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
        }, 
        r"/static/*": {"origins": "*"}
    })
    
    db.init_app(app)
    jwt = JWTManager(app)
    
    # JWT error handlers
    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({'error': 'Token has expired', 'message': 'Please login again'}), 401
    
    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({'error': 'Invalid token', 'message': 'Please login again'}), 401
    
    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({'error': 'Authorization required', 'message': 'Please provide a valid token'}), 401
    
    # Register blueprints
    app.register_blueprint(auth.bp)
    app.register_blueprint(movies.bp)
    app.register_blueprint(bookings.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(theaters.bp)
    
    # Serve static files
    @app.route('/static/movie_images/<path:filename>')
    def serve_movie_image(filename):
        try:
            static_dir = os.path.join(os.path.dirname(__file__), 'static', 'movie_images')
            return send_from_directory(static_dir, filename)
        except FileNotFoundError:
            return jsonify({'error': 'Image not found'}), 404
    
    # Health check endpoint
    @app.route('/health')
    def health():
        try:
            # Check database connection
            db.session.execute('SELECT 1')
            return {'status': 'healthy', 'database': 'connected'}, 200
        except Exception as e:
            app.logger.error(f"Health check failed: {str(e)}")
            return {'status': 'unhealthy', 'database': 'disconnected', 'error': str(e)}, 500
    
    # Global error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Resource not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        app.logger.error(f"Internal server error: {str(error)}")
        return jsonify({'error': 'Internal server error'}), 500
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        app.logger.error(f"Unhandled exception: {str(error)}", exc_info=True)
        db.session.rollback()
        return jsonify({'error': 'An unexpected error occurred'}), 500
    
    return app

def setup_logging(app):
    """Configure application logging"""
    if not app.debug:
        # Create logs directory if it doesn't exist
        if not os.path.exists('logs'):
            os.mkdir('logs')
        
        # File handler for errors
        file_handler = RotatingFileHandler('logs/movie_booking.log', maxBytes=10240000, backupCount=10)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
        ))
        file_handler.setLevel(logging.INFO)
        app.logger.addHandler(file_handler)
        
        app.logger.setLevel(logging.INFO)
        app.logger.info('Movie Booking System startup')
    else:
        # Console logging for development
        app.logger.setLevel(logging.DEBUG)

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)

