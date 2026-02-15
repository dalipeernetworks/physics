"""
User model
"""
from uuid import uuid4
from datetime import datetime
from celery import uuid
from flask_login import UserMixin
from flask_bcrypt import generate_password_hash, check_password_hash
from . import db


class User(UserMixin, db.Model):
    """User account model"""

    __tablename__ = 'users'

    id = db.Column(db.Uuid(as_uuid=True), primary_key=True, default=uuid4)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(100), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('student', 'contributor', 'moderator', 'admin', name='user_roles'), default='student', nullable=False)  # student, contributor, moderator, admin
    language_preference = db.Column(db.Enum('en', 'sw', 'kam', name='language_codes'), default='en', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime)

    # Relationships
    contributions = db.relationship('Contribution', foreign_keys='Contribution.contributor_id', back_populates='contributor', lazy='dynamic')
    votes = db.relationship('Vote', back_populates='user', lazy='dynamic')

    def __init__(self, email, username, password, role='student', language_preference='en'):
        self.email = email
        self.username = username
        self.set_password(password)
        self.role = role
        self.language_preference = language_preference

    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)

    def has_role(self, role):
        """Check if user has specific role or higher"""
        role_hierarchy = {'student': 0, 'contributor': 1, 'moderator': 2, 'admin': 3}
        return role_hierarchy.get(self.role, 0) >= role_hierarchy.get(role, 0)

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': str(self.id),  # Convert UUID to string for JSON serialization
            'email': self.email,
            'username': self.username,
            'role': self.role,
            'language_preference': self.language_preference,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login': self.last_login.isoformat() if self.last_login else None
        }

    def __repr__(self):
        return f'<User {self.username}>'
