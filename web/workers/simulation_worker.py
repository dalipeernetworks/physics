"""
Celery worker for async simulation computation
"""
from celery import Celery
import os

# Initialize Celery
celery = Celery(
    'visiki',
    broker=os.environ.get('CELERY_BROKER_URL', 'amqp://visiki:visiki@localhost:5672/'),
    backend=os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
)

celery.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
)


@celery.task(bind=True)
def compute_simulation_async(self, simulation_slug, params, language='en'):
    """
    Background task for heavy simulation computation

    Args:
        simulation_slug: Simulation identifier
        params: Computation parameters
        language: Language for labels

    Returns:
        Dictionary with job_id and frame data
    """
    import sys
    from pathlib import Path

    # Add web directory to path
    web_dir = Path(__file__).parent.parent
    sys.path.insert(0, str(web_dir))

    from services.simulation_service import SimulationService

    # Update task state
    self.update_state(state='PROGRESS', meta={'percent': 0, 'status': 'Initializing...'})

    service = SimulationService()

    # Compute based on slug
    try:
        if simulation_slug == 'double-slit-quantum-interference':
            frames = service.compute_double_slit(params, language)
        elif simulation_slug == 'spacetime-diagram':
            frames = service.compute_spacetime_diagram(params, language)
        elif simulation_slug == 'lorentz-transformation':
            frames = service.compute_lorentz_transformation(params, language)
        elif simulation_slug == 'time-dilation':
            frames = service.compute_time_dilation(params, language)
        else:
            raise ValueError(f"Unknown simulation: {simulation_slug}")

        return {
            'status': 'complete',
            'frames': frames,
            'frame_count': len(frames) if isinstance(frames, list) else 0
        }

    except Exception as e:
        self.update_state(state='FAILURE', meta={'error': str(e)})
        raise


if __name__ == '__main__':
    celery.start()
