"""
Database models
"""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Import models for easy access
from .user import User
from .content import Content
from .translation import Translation
from .contribution import Contribution, Vote

__all__ = ['db', 'User', 'Content', 'Translation', 'Contribution', 'Vote']
