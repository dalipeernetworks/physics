"""
Community blueprint - API endpoints for contributions and moderation
"""
from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from datetime import datetime

from models import db, Contribution, Content, Translation

community_bp = Blueprint('community', __name__)


@community_bp.route('/contributions', methods=['POST'])
@login_required
def submit_contribution():
    """Submit a community contribution"""
    data = request.get_json()

    # Validate required fields
    required = ['content_id', 'contribution_type', 'title']
    if not all(field in data for field in required):
        return jsonify({'error': 'Missing required fields'}), 400

    # Check if content exists
    content = Content.query.get(data['content_id'])
    if not content:
        return jsonify({'error': 'Content not found'}), 404

    # Create contribution
    contribution = Contribution(
        content_id=data['content_id'],
        contributor_id=current_user.id,
        contribution_type=data['contribution_type'],
        language_code=data.get('language_code', 'en'),
        title=data['title'],
        body=data.get('body'),
        code=data.get('code'),
        status='pending'
    )

    # If it's a translation, also create Translation record
    if data['contribution_type'] == 'translation':
        field_name = data.get('field_name', 'title')
        translated_text = data.get('translated_text') or data.get('body')

        if not translated_text:
            return jsonify({'error': 'Translation text required'}), 400

        translation = Translation(
            content_id=data['content_id'],
            language_code=data['language_code'],
            field_name=field_name,
            translated_text=translated_text,
            contributor_id=current_user.id,
            status='pending'
        )
        db.session.add(translation)

    db.session.add(contribution)
    db.session.commit()

    return jsonify({
        'message': 'Contribution submitted successfully',
        'contribution': contribution.to_dict()
    }), 201


@community_bp.route('/contributions/<int:contribution_id>', methods=['GET'])
def get_contribution(contribution_id):
    """Get contribution details"""
    contribution = Contribution.query.get(contribution_id)

    if not contribution:
        return jsonify({'error': 'Contribution not found'}), 404

    return jsonify(contribution.to_dict()), 200


@community_bp.route('/contributions/<int:contribution_id>/vote', methods=['POST'])
@login_required
def vote_contribution(contribution_id):
    """Vote on a contribution"""
    contribution = Contribution.query.get(contribution_id)

    if not contribution:
        return jsonify({'error': 'Contribution not found'}), 404

    data = request.get_json()
    vote_type = data.get('vote_type')  # 'upvote' or 'downvote'

    if vote_type not in ['upvote', 'downvote']:
        return jsonify({'error': 'Invalid vote type'}), 400

    # Add or update vote
    result_vote = contribution.add_vote(current_user.id, vote_type)

    db.session.commit()

    return jsonify({
        'message': 'Vote recorded',
        'vote': result_vote,
        'score': contribution.score
    }), 200


@community_bp.route('/moderation/queue', methods=['GET'])
@login_required
def moderation_queue():
    """Get pending contributions (moderator only)"""
    if not current_user.has_role('moderator'):
        return jsonify({'error': 'Unauthorized'}), 403

    # Get pending contributions
    pending = Contribution.query.filter_by(status='pending').order_by(
        Contribution.created_at.desc()
    ).all()

    return jsonify({
        'pending': [contrib.to_dict() for contrib in pending],
        'count': len(pending)
    }), 200


@community_bp.route('/moderation/<int:contribution_id>/approve', methods=['POST'])
@login_required
def approve_contribution(contribution_id):
    """Approve contribution (moderator only)"""
    if not current_user.has_role('moderator'):
        return jsonify({'error': 'Unauthorized'}), 403

    contribution = Contribution.query.get(contribution_id)

    if not contribution:
        return jsonify({'error': 'Contribution not found'}), 404

    contribution.approve(current_user.id)

    # If it's a translation, also approve the Translation record
    if contribution.contribution_type == 'translation':
        translation = Translation.query.filter_by(
            content_id=contribution.content_id,
            language_code=contribution.language_code,
            status='pending'
        ).first()

        if translation:
            translation.approve(current_user.id)

    db.session.commit()

    return jsonify({
        'message': 'Contribution approved',
        'contribution': contribution.to_dict()
    }), 200


@community_bp.route('/moderation/<int:contribution_id>/reject', methods=['POST'])
@login_required
def reject_contribution(contribution_id):
    """Reject contribution (moderator only)"""
    if not current_user.has_role('moderator'):
        return jsonify({'error': 'Unauthorized'}), 403

    contribution = Contribution.query.get(contribution_id)

    if not contribution:
        return jsonify({'error': 'Contribution not found'}), 404

    contribution.reject(current_user.id)

    # If it's a translation, also reject the Translation record
    if contribution.contribution_type == 'translation':
        translation = Translation.query.filter_by(
            content_id=contribution.content_id,
            language_code=contribution.language_code,
            status='pending'
        ).first()

        if translation:
            translation.reject()

    db.session.commit()

    return jsonify({
        'message': 'Contribution rejected',
        'contribution': contribution.to_dict()
    }), 200
