import requests
from config.config import config

class AssetProvider:
    def __init__(self, logger):
        self.logger = logger

    def fetch_from_pexels(self, query, per_page=5):
        """Fetch images from Pexels API"""
        headers = {
            'Authorization': config.pexels_api_key
        }
        params = {
            'query': query,
            'per_page': per_page
        }
        try:
            response = requests.get('https://api.pexels.com/v1/search', headers=headers, params=params)
            response.raise_for_status()
            return response.json().get('photos', [])
        except Exception as e:
            self.logger.error(f"Failed to fetch images from Pexels: {e}")
            return []

    def fetch_from_unsplash(self, query, per_page=5):
        """Fetch images from Unsplash API"""
        headers = {
            'Authorization': f'Client-ID {config.unsplash_access_key}'
        }
        params = {
            'query': query,
            'per_page': per_page
        }
        try:
            response = requests.get('https://api.unsplash.com/search/photos', headers=headers, params=params)
            response.raise_for_status()
            return response.json().get('results', [])
        except Exception as e:
            self.logger.error(f"Failed to fetch images from Unsplash: {e}")
            return []

