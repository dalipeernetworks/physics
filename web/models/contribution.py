"""
Contribution models
"""
from datetime import datetime
from uuid import uuid4
from . import db


class Contribution(db.Model):
    """Community contributions (explanations, examples, translations)"""

    __tablename__ = 'contributions'

    id = db.Column(db.Uuid(as_uuid=True), primary_key=True, default=uuid4())
    content_id = db.Column(db.Uuid(as_uuid=True), db.ForeignKey('content.id'), nullable=False)
    contributor_id = db.Column(db.Uuid(as_uuid=True), db.ForeignKey('users.id'), nullable=False)
    contribution_type = db.Column(db.Enum('explanation', 'code_example', 'translation', name='contribution_types'), nullable=False)
    language_code = db.Column(db.Enum('en', 'sw', 'kam', name='language_codes'))
    title = db.Column(db.String(255), nullable=False)
    body = db.Column(db.Text)
    code = db.Column(db.Text)  # For code examples
    upvotes = db.Column(db.Integer, default=0, nullable=False)
    downvotes = db.Column(db.Integer, default=0, nullable=False)
    status = db.Column(db.Enum('pending', 'approved', 'rejected', name='contribution_statuses'), default='pending', nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    reviewed_at = db.Column(db.DateTime)
    reviewed_by = db.Column(db.Uuid(as_uuid=True), db.ForeignKey('users.id'))

    # Relationships
    content = db.relationship('Content', back_populates='contributions')
    contributor = db.relationship('User', foreign_keys=[contributor_id], back_populates='contributions')
    reviewer = db.relationship('User', foreign_keys=[reviewed_by])
    votes = db.relationship('Vote', back_populates='contribution', lazy='dynamic', cascade='all, delete-orphan')

    @property
    def score(self):
        """Net score (upvotes - downvotes)"""
        return self.upvotes - self.downvotes

    def approve(self, reviewer_id):
        """Approve contribution"""
        self.status = 'approved'
        self.reviewed_by = reviewer_id
        self.reviewed_at = datetime.utcnow()

    def reject(self, reviewer_id):
        """Reject contribution"""
        self.status = 'rejected'
        self.reviewed_by = reviewer_id
        self.reviewed_at = datetime.utcnow()

    def add_vote(self, user_id, vote_type):
        """Add or update vote"""
        existing_vote = self.votes.filter_by(user_id=user_id).first()

        if existing_vote:
            # Remove old vote count
            if existing_vote.vote_type == 'upvote':
                self.upvotes -= 1
            else:
                self.downvotes -= 1

            # Update or remove vote
            if existing_vote.vote_type == vote_type:
                # Toggle off
                db.session.delete(existing_vote)
                return None
            else:
                # Change vote
                existing_vote.vote_type = vote_type
        else:
            # New vote
            new_vote = Vote(user_id=user_id, contribution_id=self.id, vote_type=vote_type)
            db.session.add(new_vote)

        # Add new vote count
        if vote_type == 'upvote':
            self.upvotes += 1
        else:
            self.downvotes += 1

        return vote_type

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'content_id': self.content_id,
            'contributor_id': self.contributor_id,
            'contribution_type': self.contribution_type,
            'language_code': self.language_code,
            'title': self.title,
            'body': self.body,
            'code': self.code,
            'score': self.score,
            'upvotes': self.upvotes,
            'downvotes': self.downvotes,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None
        }

    def __repr__(self):
        return f'<Contribution {self.id}:{self.title}>'


class Vote(db.Model):
    """User votes on contributions"""

    __tablename__ = 'votes'

    id = db.Column(db.Uuid(as_uuid=True), primary_key=True, default=uuid4())
    user_id = db.Column(db.Uuid(as_uuid=True), db.ForeignKey('users.id'), nullable=False)
    contribution_id = db.Column(db.Uuid(as_uuid=True), db.ForeignKey('contributions.id'), nullable=False)
    vote_type = db.Column(db.Enum('upvote', 'downvote', name='vote_types'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Unique constraint: one vote per user per contribution
    __table_args__ = (
        db.UniqueConstraint('user_id', 'contribution_id', name='uq_vote'),
    )

    # Relationships
    user = db.relationship('User', back_populates='votes')
    contribution = db.relationship('Contribution', back_populates='votes')

    def __repr__(self):
        return f'<Vote {self.user_id}:{self.contribution_id}:{self.vote_type}>'
