# Visiki Web Application

Interactive physics simulations platform with multilingual support.

## Quick Start

### Development Setup

1. **Copy environment file**:
   ```bash
   cp .env.example .env
   ```

2. **Start services**:
   ```bash
   cd ..
   docker-compose -f docker/docker-compose.yml up -d
   ```

3. **Initialize database**:
   ```bash
   docker-compose -f docker/docker-compose.yml exec web flask db upgrade
   docker-compose -f docker/docker-compose.yml exec web flask init-db
   ```

4. **Create admin user**:
   ```bash
   docker-compose -f docker/docker-compose.yml exec web flask create-admin
   ```

5. **Access application**:
   - Web: http://localhost:5000
   - RabbitMQ Management: http://localhost:15672 (visiki/visiki_dev_password)

### Local Development (without Docker)

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up PostgreSQL** and **Redis** locally

3. **Set environment variables**:
   ```bash
   export DATABASE_URL=postgresql://visiki:password@localhost/visiki_dev
   export REDIS_URL=redis://localhost:6379/0
   ```

4. **Initialize database**:
   ```bash
  
   flask init-db
   flask db upgrade
   flask create-admin
   ```

5. **Run development server**:
   ```bash
   python app.py
   ```

## Project Structure

```
web/
├── app.py                  # Flask application factory
├── config.py               # Configuration management
├── wsgi.py                 # WSGI entry point
├── requirements.txt        # Python dependencies
│
├── blueprints/             # Flask blueprints (API routes)
│   ├── auth.py             # Authentication endpoints
│   ├── simulations.py      # Simulation computation
│   ├── content.py          # Content retrieval
│   ├── community.py        # Contributions & moderation
│   └── pages.py            # HTML page routes
│
├── models/                 # SQLAlchemy models
│   ├── user.py             # User accounts
│   ├── content.py          # Simulations/lessons metadata
│   ├── translation.py      # i18n translations
│   └── contribution.py     # Community contributions
│
├── services/               # Business logic
│   ├── plotly_converter.py # Matplotlib → Plotly conversion
│   ├── simulation_service.py # Physics engine wrapper
│   └── ...
│
├── templates/              # Jinja2 HTML templates
│   ├── base.html           # Base layout
│   ├── index.html          # Landing page
│   └── simulations/
│       └── player.html     # Simulation player
│
├── static/                 # Frontend assets
│   ├── css/
│   ├── js/
│   └── assets/
│
└── migrations/             # Database migrations
```

## API Endpoints

### Authentication (`/api/v1/auth`)
- `POST /register` - User registration
- `POST /login` - Login (returns JWT)
- `POST /logout` - Logout
- `GET /profile` - Get user profile
- `PUT /profile` - Update profile

### Simulations (`/api/v1/simulations`)
- `GET /list` - List simulations
- `GET /<slug>/metadata` - Simulation info
- `POST /<slug>/compute` - Compute simulation
- `GET /<slug>/frames/<job_id>` - Get frames

### Community (`/api/v1/community`)
- `POST /contributions` - Submit contribution
- `POST /contributions/<id>/vote` - Vote
- `GET /moderation/queue` - Pending queue (moderator)
- `POST /moderation/<id>/approve` - Approve (moderator)

## Flask CLI Commands

```bash
# Initialize database
flask init-db

# Create admin user
flask create-admin

# Run database migrations
flask db init
flask db upgrade
flask db migrate -m "message"

# Run development server
flask run
```

## Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=web tests/
```

## Deployment

See [DEPLOYMENT.md](../DEPLOYMENT.md) for production deployment instructions.

## Contributing

See [CONTRIBUTING.md](../CONTRIBUTING.md) for contribution guidelines.

## License

MIT License - See [LICENSE](../LICENSE)
