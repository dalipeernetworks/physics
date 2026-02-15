"""
Content model
"""
from datetime import datetime
from uuid import uuid4
from . import db


class Content(db.Model):
    """Simulation and lesson content metadata"""

    __tablename__ = 'content'

    id = db.Column(db.Uuid(as_uuid=True), primary_key=True, default=uuid4)
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)
    type = db.Column(db.Enum('simulation', 'lesson', 'example', name='content_types'), nullable=False)  # 'simulation', 'lesson', 'example'
    topic = db.Column(db.Enum('quantum_mechanics', 'relativity', name='content_topics'), nullable=False, index=True)  # 'quantum_mechanics', 'relativity'
    module_path = db.Column(db.String(255))  # Path to Python script
    default_language = db.Column(db.Enum('en', 'sw', 'kam', name='language_codes'), default='en', nullable=False)
    difficulty = db.Column(db.Enum('beginner', 'intermediate', 'advanced', name='difficulty_levels'))  # 'beginner', 'intermediate', 'advanced'
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Default English content (fallback when no translation)
    default_title = db.Column(db.String(255), nullable=False)
    default_description = db.Column(db.Text)

    # Relationships
    translations = db.relationship('Translation', back_populates='content', lazy='dynamic', cascade='all, delete-orphan')
    contributions = db.relationship('Contribution', back_populates='content', lazy='dynamic')

    def get_title(self, language='en'):
        """Get title in specified language (fallback to default)"""
        if language == self.default_language:
            return self.default_title

        translation = self.translations.filter_by(
            language_code=language,
            field_name='title',
            status='approved'
        ).first()

        return translation.translated_text if translation else self.default_title

    def get_description(self, language='en'):
        """Get description in specified language (fallback to default)"""
        if language == self.default_language:
            return self.default_description

        translation = self.translations.filter_by(
            language_code=language,
            field_name='description',
            status='approved'
        ).first()

        return translation.translated_text if translation else self.default_description

    def to_dict(self, language='en'):
        """Convert to dictionary with localized content"""
        return {
            'id': self.id,
            'slug': self.slug,
            'type': self.type,
            'topic': self.topic,
            'difficulty': self.difficulty,
            'title': self.get_title(language),
            'description': self.get_description(language),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def __repr__(self):
        return f'<Content {self.slug}>'
