import os
from dotenv import load_dotenv

# Load .env if available
load_dotenv()

# Basic config structure
PEXELS_API_KEY = os.getenv("PEXELS_API_KEY", "")
PIXABAY_API_KEY = os.getenv("PIXABAY_API_KEY", "")
UNSPLASH_ACCESS_KEY = os.getenv("UNSPLASH_ACCESS_KEY", "")
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
GOOGLE_TRENDS_EMAIL = os.getenv("GOOGLE_TRENDS_EMAIL", "")
GOOGLE_TRENDS_PASS = os.getenv("GOOGLE_TRENDS_PASS", "")
FREESOUND_API_KEY = os.getenv("FREESOUND_API_KEY", "")
# Add more configs as needed

DATA_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'data')
VIDEO_OUTPUT_DIR = os.path.join(DATA_FOLDER, 'videos')
LOG_DIR = os.path.join(DATA_FOLDER, 'logs')

