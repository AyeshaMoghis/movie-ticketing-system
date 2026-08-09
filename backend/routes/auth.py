from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
import bcrypt
from database import db, User, Admin
from datetime import datetime
from validators import (
    require_fields, validate_email, validate_phone, 
    validate_password, sanitize_string
)

bp = Blueprint('auth', __name__, url_prefix='/api/auth')

@bp.route('/register/user', methods=['POST'])
@require_fields('name', 'email', 'password')
def register_user():
    try:
        data = request.get_json()
        
        # Validate email format
        email = data['email'].lower().strip()
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Check if user exists
        if User.query.filter_by(Email=email).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Validate password
        is_valid, error_msg = validate_password(data['password'])
        if not is_valid:
            return jsonify({'error': error_msg}), 400
        
        # Validate phone if provided
        phone = data.get('phone', '').strip()
        if phone and not validate_phone(phone):
            return jsonify({'error': 'Invalid phone number format'}), 400
        
        # Sanitize name
        name = sanitize_string(data['name'], max_length=100)
        if not name:
            return jsonify({'error': 'Name is required'}), 400
        
        # Hash password
        hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())
        
        # Create user
        user = User(
            Name=name,
            Email=email,
            Password=hashed_password.decode('utf-8'),
            Phone=phone
        )
        
        db.session.add(user)
        db.session.commit()
        
        current_app.logger.info(f"New user registered: {email}")
        
        return jsonify({'message': 'User registered successfully', 'user': user.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error registering user: {str(e)}", exc_info=True)
        return jsonify({'error': 'Registration failed', 'details': str(e)}), 500

@bp.route('/register/admin', methods=['POST'])
@require_fields('name', 'email', 'password')
def register_admin():
    try:
        data = request.get_json()
        
        # Validate email format
        email = data['email'].lower().strip()
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        # Check if admin exists
        if Admin.query.filter_by(Email=email).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        # Validate password
        is_valid, error_msg = validate_password(data['password'])
        if not is_valid:
            return jsonify({'error': error_msg}), 400
        
        # Sanitize name
        name = sanitize_string(data['name'], max_length=100)
        if not name:
            return jsonify({'error': 'Name is required'}), 400
        
        # Hash password
        hashed_password = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt())
        
        # Create admin
        admin = Admin(
            Name=name,
            Email=email,
            Password=hashed_password.decode('utf-8')
        )
        
        db.session.add(admin)
        db.session.commit()
        
        current_app.logger.info(f"New admin registered: {email}")
        
        return jsonify({'message': 'Admin registered successfully', 'admin': admin.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error registering admin: {str(e)}", exc_info=True)
        return jsonify({'error': 'Registration failed', 'details': str(e)}), 500
        db.session.commit()
        
        return jsonify({'message': 'Admin registered successfully', 'admin': admin.to_dict()}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@bp.route('/login/user', methods=['POST'])
def login_user():
    try:
        data = request.get_json()
        
        user = User.query.filter_by(Email=data['email']).first()
        
        if not user:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        if not bcrypt.checkpw(data['password'].encode('utf-8'), user.Password.encode('utf-8')):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Update last login
        user.Last_Login = datetime.utcnow()
        db.session.commit()
        
        # Create token
        access_token = create_access_token(identity={'id': user.User_ID, 'type': 'user'})
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/login/admin', methods=['POST'])
def login_admin():
    try:
        data = request.get_json()
        
        # Accept either 'username' or 'email' field for backward compatibility
        username = data.get('username') or data.get('email')
        
        # For admin, search by Email field (which contains username like 'ADMIN')
        admin = Admin.query.filter_by(Email=username).first()
        
        if not admin:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        if not bcrypt.checkpw(data['password'].encode('utf-8'), admin.Password.encode('utf-8')):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Update last login
        admin.Last_Login = datetime.utcnow()
        db.session.commit()
        
        # Create token
        access_token = create_access_token(identity={'id': admin.Admin_ID, 'type': 'admin'})
        
        return jsonify({
            'message': 'Login successful',
            'access_token': access_token,
            'admin': admin.to_dict()
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    try:
        identity = get_jwt_identity()
        
        if identity['type'] == 'user':
            user = User.query.get(identity['id'])
            if user:
                return jsonify({'user': user.to_dict(), 'type': 'user'}), 200
        else:
            admin = Admin.query.get(identity['id'])
            if admin:
                return jsonify({'admin': admin.to_dict(), 'type': 'admin'}), 200
        
        return jsonify({'error': 'User not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500
