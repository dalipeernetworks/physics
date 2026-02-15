"""
Content blueprint - API endpoints for lessons and content
"""
from flask import Blueprint, request, jsonify
from flask_login import current_user

from models import db, Content

content_bp = Blueprint('content', __name__)


@content_bp.route('/lessons', methods=['GET'])
def list_lessons():
    """List all lessons (filterable)"""
    # Get language preference
    language = request.args.get('lang', 'en')
    if current_user.is_authenticated:
        language = current_user.language_preference

    # Filters
    topic = request.args.get('topic')
    difficulty = request.args.get('difficulty')

    query = Content.query

    if topic:
        query = query.filter_by(topic=topic)
    if difficulty:
        query = query.filter_by(difficulty=difficulty)

    lessons = query.all()

    return jsonify({
        'lessons': [lesson.to_dict(language) for lesson in lessons],
        'count': len(lessons)
    }), 200


@content_bp.route('/lessons/<int:content_id>', methods=['GET'])
def get_lesson(content_id):
    """Get lesson content"""
    lesson = Content.query.get(content_id)

    if not lesson:
        return jsonify({'error': 'Lesson not found'}), 404

    # Get language preference
    language = request.args.get('lang', 'en')
    if current_user.is_authenticated:
        language = current_user.language_preference

    return jsonify(lesson.to_dict(language)), 200


@content_bp.route('/search', methods=['GET'])
def search_content():
    """Search content by keyword"""
    query_str = request.args.get('q', '')
    language = request.args.get('lang', 'en')

    if not query_str:
        return jsonify({'results': [], 'count': 0}), 200

    # Simple search in title and description
    # TODO: Implement full-text search with PostgreSQL
    results = Content.query.filter(
        db.or_(
            Content.default_title.ilike(f'%{query_str}%'),
            Content.default_description.ilike(f'%{query_str}%')
        )
    ).all()

    return jsonify({
        'results': [content.to_dict(language) for content in results],
        'count': len(results),
        'query': query_str
    }), 200
