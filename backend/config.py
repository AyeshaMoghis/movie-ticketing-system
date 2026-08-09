import os
from dotenv import load_dotenv
from urllib.parse import quote_plus
import sys

load_dotenv()

class Config:
    """Application configuration with validation"""
    
    # Secret Key Configuration
    SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Warn if using default secret key in production
    if SECRET_KEY == 'dev-secret-key-change-in-production':
        print("⚠️  WARNING: Using default secret key. Please set JWT_SECRET_KEY in production!")
    
    # Database configuration - Using MySQL
    DATABASE_HOST = os.getenv('DATABASE_HOST', 'localhost')
    DATABASE_USER = os.getenv('DATABASE_USER', 'root')
    DATABASE_PASSWORD = os.getenv('DATABASE_PASSWORD', '')
    DATABASE_NAME = os.getenv('DATABASE_NAME', 'movie_booking_db')
    
    # Validate required database configuration
    if not DATABASE_NAME:
        print("❌ ERROR: DATABASE_NAME is required!")
        sys.exit(1)
    
    # URL encode password to handle special characters
    encoded_password = quote_plus(DATABASE_PASSWORD) if DATABASE_PASSWORD else ''
    SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{DATABASE_USER}:{encoded_password}@{DATABASE_HOST}/{DATABASE_NAME}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Connection pool configuration for better performance
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 10,
        'pool_recycle': 3600,
        'pool_pre_ping': True,  # Verify connections before using
        'max_overflow': 20
    }
    
    # JWT Configuration
    JWT_SECRET_KEY = SECRET_KEY
    JWT_ACCESS_TOKEN_EXPIRES = 86400  # 24 hours
    
    # File Upload Configuration
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB max file size
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'movie_images')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    # Security Configuration
    JSON_SORT_KEYS = False
    PROPAGATE_EXCEPTIONS = True
    
    @staticmethod
    def validate():
        """Validate critical configuration"""
        errors = []
        
        if not Config.DATABASE_NAME:
            errors.append("DATABASE_NAME is required")
        
        if Config.SECRET_KEY == 'dev-secret-key-change-in-production':
            errors.append("JWT_SECRET_KEY should be set in production")
        
        if errors:
            print("\n❌ Configuration Errors:")
            for error in errors:
                print(f"  - {error}")
            return False
        
        print("✅ Configuration validated successfully")
        return True
