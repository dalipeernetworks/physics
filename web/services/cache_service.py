"""
Enhanced caching service for simulation results

Provides in-memory caching with LRU eviction, hit tracking, and preset warming.
Ready for future migration to Redis.
"""
import time
import json
import hashlib
from pathlib import Path


class CacheService:
    """In-memory cache with LRU eviction and preset warming"""

    def __init__(self, max_size=100):
        """
        Initialize cache service

        Args:
            max_size: Maximum number of entries before eviction
        """
        self._cache = {}  # {cache_key: {data, timestamp, hits, last_access}}
        self._max_size = max_size

    def get(self, cache_key):
        """
        Get cached data by key

        Args:
            cache_key: Cache key (SHA256 hash)

        Returns:
            Cached data if found, None otherwise
        """
        if cache_key in self._cache:
            entry = self._cache[cache_key]
            entry['hits'] += 1
            entry['last_access'] = time.time()
            return entry['data']
        return None

    def set(self, cache_key, data):
        """
        Store data in cache

        Args:
            cache_key: Cache key (SHA256 hash)
            data: Data to cache
        """
        # Evict LRU entry if at capacity
        if len(self._cache) >= self._max_size:
            self._evict_lru()

        self._cache[cache_key] = {
            'data': data,
            'timestamp': time.time(),
            'hits': 0,
            'last_access': time.time()
        }

    def has(self, cache_key):
        """Check if key exists in cache"""
        return cache_key in self._cache

    def _evict_lru(self):
        """Evict least recently used entry"""
        if not self._cache:
            return

        # Find entry with oldest last_access
        lru_key = min(
            self._cache.keys(),
            key=lambda k: self._cache[k]['last_access']
        )
        del self._cache[lru_key]

    def warm_presets(self, simulation_service):
        """
        Pre-compute and cache preset configurations

        Args:
            simulation_service: SimulationService instance
        """
        try:
            presets = simulation_service.load_presets()
            warmed_count = 0

            for slug, config in presets.items():
                for preset in config.get('presets', []):
                    params = preset['params']

                    # Generate cache key (same as in simulations.py)
                    params_str = json.dumps(params, sort_keys=True)
                    cache_key = hashlib.sha256(
                        f"{slug}:{params_str}".encode()
                    ).hexdigest()

                    # Skip if already cached
                    if self.has(cache_key):
                        continue

                    # Compute and cache
                    try:
                        if slug == 'double-slit-quantum-interference':
                            frames = simulation_service.compute_double_slit(params, 'en')
                            job_id = f"preset_{preset['id']}"

                            self.set(cache_key, {
                                'job_id': job_id,
                                'frames': frames
                            })
                            warmed_count += 1

                    except Exception as e:
                        print(f"Failed to warm preset {preset['id']}: {e}")
                        continue

            return warmed_count

        except Exception as e:
            print(f"Cache warming failed: {e}")
            return 0

    def get_stats(self):
        """
        Get cache statistics

        Returns:
            Dictionary with cache stats
        """
        if not self._cache:
            return {
                'size': 0,
                'max_size': self._max_size,
                'hit_rate': 0,
                'entries': []
            }

        total_hits = sum(entry['hits'] for entry in self._cache.values())

        # Top entries by hits
        top_entries = sorted(
            [
                {
                    'key': key[:16] + '...',  # Truncate for readability
                    'hits': entry['hits'],
                    'age_seconds': int(time.time() - entry['timestamp'])
                }
                for key, entry in self._cache.items()
            ],
            key=lambda x: x['hits'],
            reverse=True
        )[:10]

        return {
            'size': len(self._cache),
            'max_size': self._max_size,
            'total_hits': total_hits,
            'avg_hits_per_entry': total_hits / len(self._cache) if self._cache else 0,
            'top_entries': top_entries
        }

    def clear(self):
        """Clear all cache entries"""
        self._cache.clear()
