"""
Visiki Physics Web Platform - Flask Application
"""
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_babel import Babel
from flask_bcrypt import Bcrypt
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from config import config_by_name
from models import db, User


# Extensions
migrate = Migrate()
login_manager = LoginManager()
babel = Babel()
bcrypt = Bcrypt()
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["100 per hour"]
)


def create_app(config_name=None):
    """Application factory"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    
    bcrypt.init_app(app)
    limiter.init_app(app)
    CORS(app, origins=app.config['CORS_ORIGINS'])

    # Configure login manager
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'

    @login_manager.user_loader
    def load_user(user_id):
        from uuid import UUID
        try:
            # Convert string to UUID if needed
            if isinstance(user_id, str):
                user_id = UUID(user_id)
            return User.query.get(user_id)
        except (ValueError, AttributeError):
            return None

    # Babel locale selector
    def get_locale():
        # 1. Check user preference (if logged in)
        from flask_login import current_user
        if current_user.is_authenticated:
            return current_user.language_preference

        # 2. Check URL parameter (?lang=kam)
        lang = request.args.get('lang')
        if lang in app.config['BABEL_SUPPORTED_LOCALES']:
            return lang

        # 3. Check Accept-Language header
        return request.accept_languages.best_match(
            app.config['BABEL_SUPPORTED_LOCALES']
        ) or app.config['BABEL_DEFAULT_LOCALE']
    babel.init_app(app, locale_selector=get_locale)
    # Register blueprints
    from blueprints.auth import auth_bp
    from blueprints.simulations import simulations_bp
    from blueprints.content import content_bp
    from blueprints.community import community_bp

    app.register_blueprint(auth_bp, url_prefix='/api/v1/auth')
    app.register_blueprint(simulations_bp, url_prefix='/api/v1/simulations')
    app.register_blueprint(content_bp, url_prefix='/api/v1/content')
    app.register_blueprint(community_bp, url_prefix='/api/v1/community')

    # Register page routes
    from blueprints.pages import pages_bp
    app.register_blueprint(pages_bp)

    # Warm cache with presets on startup
    with app.app_context():
        try:
            from blueprints.simulations import cache_service, simulation_service
            warmed_count = cache_service.warm_presets(simulation_service)
            app.logger.info(f"Cache warmed with {warmed_count} preset configurations")
        except Exception as e:
            app.logger.warning(f"Cache warming failed: {e}")

    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Not found'}), 404
        from flask import render_template
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        if request.path.startswith('/api/'):
            return jsonify({'error': 'Internal server error'}), 500
        from flask import render_template
        return render_template('errors/500.html'), 500

    # CLI commands
    @app.cli.command()
    def init_db():
        """Initialize database with default content"""
        db.create_all()
        print("Database tables created")

        # Create default content entries
        from models import Content
        simulations = [
            {
                'slug': 'double-slit-quantum-interference',
                'type': 'simulation',
                'topic': 'quantum_mechanics',
                'module_path': 'quantum_mechanics/double_slit_comprehensive.py',
                'difficulty': 'intermediate',
                'default_title': 'Quantum Double-Slit Interference',
                'default_description': 'Explore wave-particle duality through interactive visualization of quantum interference'
            },
            {
                'slug': 'spacetime-diagram',
                'type': 'simulation',
                'topic': 'relativity',
                'module_path': 'relativity/01_spacetime_diagram.py',
                'difficulty': 'beginner',
                'default_title': 'Spacetime Diagram',
                'default_description': 'Visualize worldlines, light cones, and Minkowski geometry in special relativity'
            },
            {
                'slug': 'lorentz-transformation',
                'type': 'simulation',
                'topic': 'relativity',
                'module_path': 'relativity/02_lorentz_transformation.py',
                'difficulty': 'intermediate',
                'default_title': 'Lorentz Transformation',
                'default_description': 'See how coordinates transform between reference frames moving at relativistic speeds'
            },
            {
                'slug': 'time-dilation',
                'type': 'simulation',
                'topic': 'relativity',
                'module_path': 'relativity/03_time_dilation.py',
                'difficulty': 'beginner',
                'default_title': 'Time Dilation',
                'default_description': 'Understand the twin paradox and how time slows down for moving objects'
            }
        ]

        for sim_data in simulations:
            existing = Content.query.filter_by(slug=sim_data['slug']).first()
            if not existing:
                sim = Content(**sim_data)
                db.session.add(sim)

        db.session.commit()
        print(f"Created {len(simulations)} simulation entries")

    @app.cli.command()
    def create_admin():
        """Create admin user"""
        email = input("Admin email: ")
        username = input("Admin username: ")
        password = input("Admin password: ")

        existing = User.query.filter_by(email=email).first()
        if existing:
            print(f"User {email} already exists")
            return

        admin = User(
            email=email,
            username=username,
            password=password,
            role='admin',
            language_preference='en'
        )
        db.session.add(admin)
        db.session.commit()
        print(f"Admin user {username} created successfully")

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
