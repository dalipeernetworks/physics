"""
Simulations blueprint - API endpoints for physics simulations
"""
from flask import Blueprint, request, jsonify
from flask_login import current_user
import hashlib
import json
import uuid

from models import db, Content
from services.simulation_service import SimulationService
from services.cache_service import CacheService

simulations_bp = Blueprint('simulations', __name__)
simulation_service = SimulationService()

# Enhanced cache service with LRU eviction
cache_service = CacheService(max_size=100)


@simulations_bp.route('/list', methods=['GET'])
def list_simulations():
    """List all available simulations"""
    # Get language preference
    language = request.args.get('lang', 'en')
    if current_user.is_authenticated:
        language = current_user.language_preference

    # Query simulations
    topic = request.args.get('topic')  # Filter by topic
    difficulty = request.args.get('difficulty')  # Filter by difficulty

    query = Content.query.filter_by(type='simulation')

    if topic:
        query = query.filter_by(topic=topic)
    if difficulty:
        query = query.filter_by(difficulty=difficulty)

    simulations = query.all()

    return jsonify({
        'simulations': [sim.to_dict(language) for sim in simulations],
        'count': len(simulations)
    }), 200


@simulations_bp.route('/<slug>/metadata', methods=['GET'])
def get_simulation_metadata(slug):
    """Get simulation metadata (parameters, defaults)"""
    # Check if simulation exists
    simulation = Content.query.filter_by(slug=slug, type='simulation').first()
    if not simulation:
        return jsonify({'error': 'Simulation not found'}), 404

    # Get metadata from service
    metadata = simulation_service.get_simulation_metadata(slug)

    # Get language preference
    language = request.args.get('lang', 'en')
    if current_user.is_authenticated:
        language = current_user.language_preference

    return jsonify({
        'slug': slug,
        'title': simulation.get_title(language),
        'description': simulation.get_description(language),
        'metadata': metadata
    }), 200


@simulations_bp.route('/<slug>/compute', methods=['POST'])
def compute_simulation(slug):
    """
    Compute simulation frames

    Request body:
        {
            "params": {
                "wavelength": 0.5,
                "num_frames": 60,
                ...
            },
            "language": "en"
        }

    Response:
        {
            "job_id": "uuid",
            "status": "complete",
            "frames": [...],
            "cache_hit": false
        }
    """
    # Check if simulation exists
    simulation = Content.query.filter_by(slug=slug, type='simulation').first()
    if not simulation:
        return jsonify({'error': 'Simulation not found'}), 404

    # Get parameters
    data = request.get_json() or {}
    params = data.get('params', {})
    language = data.get('language', 'en')

    # Generate cache key based on slug + params
    params_str = json.dumps(params, sort_keys=True)
    cache_key = hashlib.sha256(f"{slug}:{params_str}".encode()).hexdigest()

    # Check cache
    cached_result = cache_service.get(cache_key)
    if cached_result:
        return jsonify({
            'job_id': cached_result['job_id'],
            'status': 'complete',
            'frames': cached_result['frames'],
            'cache_hit': True
        }), 200

    # Compute simulation based on slug
    try:
        import logging
        import traceback

        logging.info(f"Computing simulation: {slug} with params: {params}")

        if slug == 'double-slit-quantum-interference':
            frames = simulation_service.compute_double_slit(params, language)
        elif slug == 'spacetime-diagram':
            frames = simulation_service.compute_spacetime_diagram(params, language)
        elif slug == 'lorentz-transformation':
            frames = simulation_service.compute_lorentz_transformation(params, language)
        elif slug == 'time-dilation':
            frames = simulation_service.compute_time_dilation(params, language)
        else:
            return jsonify({'error': 'Simulation not implemented'}), 501

        # Generate job ID
        job_id = str(uuid.uuid4())

        # Cache result
        cache_service.set(cache_key, {
            'job_id': job_id,
            'frames': frames
        })

        logging.info(f"Simulation complete: {len(frames)} frames generated")

        return jsonify({
            'job_id': job_id,
            'status': 'complete',
            'frames': frames,
            'frame_count': len(frames) if isinstance(frames, list) else 0,
            'cache_hit': False
        }), 200

    except Exception as e:
        import logging
        import traceback
        logging.error(f"Simulation failed: {str(e)}")
        logging.error(traceback.format_exc())
        return jsonify({
            'error': 'Simulation computation failed',
            'message': str(e),
            'type': type(e).__name__
        }), 500


@simulations_bp.route('/<slug>/frames/<job_id>', methods=['GET'])
def get_simulation_frames(slug, job_id):
    """Get computed simulation frames by job ID"""
    # Search cache for job_id
    for cache_key, cache_entry in cache_service._cache.items():
        cached_data = cache_entry['data']
        if cached_data['job_id'] == job_id:
            return jsonify({
                'job_id': job_id,
                'status': 'complete',
                'frames': cached_data['frames'],
                'frame_count': len(cached_data['frames'])
            }), 200

    return jsonify({'error': 'Job not found'}), 404


@simulations_bp.route('/<slug>/params', methods=['GET'])
def get_simulation_params(slug):
    """Get available parameter ranges for simulation"""
    metadata = simulation_service.get_simulation_metadata(slug)

    if not metadata:
        return jsonify({'error': 'Simulation not found'}), 404

    return jsonify({
        'slug': slug,
        'parameters': metadata.get('parameters', {})
    }), 200


@simulations_bp.route('/<slug>/presets', methods=['GET'])
def get_presets(slug):
    """Get available presets for simulation"""
    # Get language preference
    language = request.args.get('lang', 'en')
    if current_user.is_authenticated:
        language = current_user.language_preference

    # Load presets
    presets = simulation_service.load_presets()
    simulation_config = presets.get(slug, {})

    if not simulation_config:
        return jsonify({'slug': slug, 'presets': []}), 200

    # Localize preset names and descriptions
    localized_presets = []
    for preset in simulation_config.get('presets', []):
        localized_presets.append({
            'id': preset['id'],
            'name': preset['name'].get(language, preset['name'].get('en', '')),
            'description': preset['description'].get(language, preset['description'].get('en', '')),
            'params': preset['params'],
            'tags': preset.get('tags', [])
        })

    return jsonify({
        'slug': slug,
        'presets': localized_presets
    }), 200
