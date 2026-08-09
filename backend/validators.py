"""Input validation utilities for API endpoints"""
import re
from functools import wraps
from flask import request, jsonify

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_phone(phone):
    """Validate phone number format (optional, basic validation)"""
    if not phone:
        return True
    pattern = r'^\+?1?\d{9,15}$'
    return re.match(pattern, phone.replace('-', '').replace(' ', '')) is not None

def validate_password(password):
    """Validate password strength"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    return True, None

def validate_rating(rating):
    """Validate movie rating (0-10)"""
    try:
        rating_float = float(rating)
        return 0 <= rating_float <= 10
    except (ValueError, TypeError):
        return False

def validate_positive_integer(value, field_name="Value"):
    """Validate positive integer"""
    try:
        int_value = int(value)
        if int_value <= 0:
            return False, f"{field_name} must be positive"
        return True, None
    except (ValueError, TypeError):
        return False, f"{field_name} must be a valid integer"

def sanitize_string(text, max_length=None):
    """Sanitize string input by removing dangerous characters"""
    if not text:
        return text
    
    # Remove null bytes
    text = text.replace('\x00', '')
    
    # Trim whitespace
    text = text.strip()
    
    # Limit length if specified
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    return text

def require_fields(*required_fields):
    """Decorator to validate required fields in request JSON"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            data = request.get_json()
            if not data:
                return jsonify({'error': 'Request body must be JSON'}), 400
            
            missing_fields = [field for field in required_fields if field not in data or not data[field]]
            if missing_fields:
                return jsonify({
                    'error': 'Missing required fields',
                    'missing': missing_fields
                }), 400
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def validate_image_data(base64_string):
    """Validate base64 image data"""
    if not base64_string:
        return False, "Image data is required"
    
    # Check if it has the data URL prefix
    if not base64_string.startswith('data:image/'):
        return False, "Invalid image format"
    
    # Check size (rough estimate: base64 is ~1.37x original size)
    # 10MB * 1.37 = ~13.7MB in base64
    if len(base64_string) > 13700000:
        return False, "Image size exceeds 10MB limit"
    
    return True, None

class ValidationError(Exception):
    """Custom validation error exception"""
    def __init__(self, message, field=None):
        self.message = message
        self.field = field
        super().__init__(self.message)
