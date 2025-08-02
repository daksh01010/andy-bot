"""
assets_gen.py
Downloads or generates royalty-free images & video clips for specified topics.
"""
import requests
from config import PEXELS_API_KEY, PIXABAY_API_KEY, UNSPLASH_ACCESS_KEY

def fetch_pexels_images(query, num=3):
    headers = {"Authorization": PEXELS_API_KEY}
    url = f"https://api.pexels.com/v1/search?query={query}&per_page={num}"
    r = requests.get(url, headers=headers)
    if r.status_code == 200:
        return [photo['src']['original'] for photo in r.json().get('photos', [])]
    return []

def fetch_pixabay_images(query, num=3):
    url = f"https://pixabay.com/api/?key={PIXABAY_API_KEY}&q={query}&per_page={num}"
    r = requests.get(url)
    if r.status_code == 200:
        return [hit['largeImageURL'] for hit in r.json().get('hits', [])]
    return []

def fetch_unsplash_images(query, num=3):
    url = f"https://api.unsplash.com/search/photos?query={query}&client_id={UNSPLASH_ACCESS_KEY}&per_page={num}"
    r = requests.get(url)
    if r.status_code == 200:
        return [photo['urls']['full'] for photo in r.json().get('results', [])]
    return []

def fetch_images(query, num=3):
    images = fetch_pexels_images(query, num)
    images += fetch_pixabay_images(query, num)
    images += fetch_unsplash_images(query, num)
    return images[:num]

# Add similar for video/AI-gen using Craiyon, StabilityAI, etc.
