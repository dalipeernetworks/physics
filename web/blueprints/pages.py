"""
Pages blueprint - HTML routes for templates
"""
from flask import Blueprint, render_template, abort
from flask_login import current_user

from models import Content

pages_bp = Blueprint('pages', __name__)


@pages_bp.route('/')
def index():
    """Landing page"""
    # Get language
    language = 'en'
    if current_user.is_authenticated:
        language = current_user.language_preference

    # Get featured simulations
    simulations = Content.query.filter_by(type='simulation').limit(4).all()

    return render_template(
        'index.html',
        simulations=simulations,
        language=language
    )


@pages_bp.route('/simulations/<slug>')
def simulation_page(slug):
    """Simulation player page"""
    simulation = Content.query.filter_by(slug=slug, type='simulation').first()

    if not simulation:
        abort(404)

    # Get language
    language = 'en'
    if current_user.is_authenticated:
        language = current_user.language_preference

    return render_template(
        'simulations/player.html',
        simulation=simulation,
        language=language
    )


@pages_bp.route('/contribute')
def contribute_page():
    """Contribution page"""
    return render_template('community/contribute.html')


@pages_bp.route('/moderation')
def moderation_page():
    """Moderation dashboard (moderator only)"""
    if not current_user.is_authenticated or not current_user.has_role('moderator'):
        abort(403)

    return render_template('moderation/dashboard.html')


@pages_bp.route('/about')
def about():
    """About page"""
    return render_template('about.html')


@pages_bp.route('/login')
def login_page():
    """Login/Signup page"""
    # Get language
    language = 'en'
    if current_user.is_authenticated:
        # Redirect to home if already logged in
        from flask import redirect, url_for
        return redirect(url_for('pages.index'))

    from flask import request
    language = request.args.get('lang', 'en')

    return render_template('auth/login.html', language=language)
