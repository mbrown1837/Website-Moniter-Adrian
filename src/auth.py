"""
Authentication module for Website Monitoring System
Simple single-user authentication with Flask-Login
"""

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
import os

class User(UserMixin):
    """Simple user class for single-user authentication"""
    
    def __init__(self, id, username, password_hash):
        self.id = id
        self.username = username
        self.password_hash = password_hash
    
    def check_password(self, password):
        """Verify password against hash"""
        return check_password_hash(self.password_hash, password)
    
    @staticmethod
    def get_default_user():
        """Get the default admin user from environment variables"""
        username = os.environ.get('ADMIN_USERNAME', 'digitalclics')
        password = os.environ.get('ADMIN_PASSWORD', '123Adrian@#')
        
        # Generate password hash
        password_hash = generate_password_hash(password)
        
        return User(id='1', username=username, password_hash=password_hash)
    
    @staticmethod
    def get_by_username(username):
        """Get user by username (single user system)"""
        default_user = User.get_default_user()
        if username == default_user.username:
            return default_user
        return None
    
    @staticmethod
    def get_by_id(user_id):
        """Get user by ID (single user system)"""
        if user_id == '1':
            return User.get_default_user()
        return None


def init_auth(app):
    """Initialize authentication for Flask app"""
    from flask_login import LoginManager
    
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.get_by_id(user_id)
    
    return login_manager
