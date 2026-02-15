"""
Translation model
"""
from datetime import datetime
from uuid import uuid4
from . import db


class Translation(db.Model):
    """Content translations (i18n)"""

    __tablename__ = 'translations'

    id = db.Column(db.Uuid(as_uuid=True), primary_key=True, default=uuid4())
    content_id = db.Column(db.Uuid(as_uuid=True), db.ForeignKey('content.id', ondelete='CASCADE'), nullable=False)
    language_code = db.Column(db.Enum('en', 'sw', 'kam', name='language_codes'), nullable=False, index=True)
    field_name = db.Column(db.Enum('title', 'description', 'explanation', name='translation_fields'), nullable=False)  # 'title', 'description', 'explanation'
    translated_text = db.Column(db.Text, nullable=False)
    contributor_id = db.Column(db.Uuid(as_uuid=True), db.ForeignKey('users.id'))
    status = db.Column(db.Enum('pending', 'approved', 'rejected', name='translation_statuses'), default='pending', nullable=False)  # pending, approved, rejected
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    approved_at = db.Column(db.DateTime)
    approved_by = db.Column(db.Uuid(as_uuid=True), db.ForeignKey('users.id'))

    # Unique constraint: one translation per (content, language, field)
    __table_args__ = (
        db.UniqueConstraint('content_id', 'language_code', 'field_name', name='uq_translation'),
    )

    # Relationships
    content = db.relationship('Content', back_populates='translations')
    contributor = db.relationship('User', foreign_keys=[contributor_id])
    approver = db.relationship('User', foreign_keys=[approved_by])

    def approve(self, approver_id):
        """Approve translation"""
        self.status = 'approved'
        self.approved_by = approver_id
        self.approved_at = datetime.utcnow()

    def reject(self, approver_id):
        """Reject translation"""
        self.status = 'rejected'
        self.approved_by = approver_id
        self.approved_at = datetime.utcnow()

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'content_id': self.content_id,
            'language_code': self.language_code,
            'field_name': self.field_name,
            'translated_text': self.translated_text,
            'contributor_id': self.contributor_id,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'approved_at': self.approved_at.isoformat() if self.approved_at else None,
            'approved_by': self.approved_by
        }

    def __repr__(self):
        return f'<Translation {self.language_code}:{self.field_name}:{self.status}>'
