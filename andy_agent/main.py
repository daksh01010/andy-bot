"""
main.py
Main orchestration loop for ANDY-Agent: trending topic discovery, scripting, asset fetch, video edit, upload, and analytics learning.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from utils import ensure_dirs
from trend_discovery import get_trends
from script_gen import generate_video_script, generate_title_and_tags
from assets_gen import fetch_images
from video_edit import compose_video
#from upload import upload_video
#from analytics import fetch_video_analytics

def main():
    ensure_dirs()
    trends = get_trends()
    for trend in trends[:1]:  # Limit to 1 trend per run for demo
        print(f"Trend chosen: {trend}")
        script = generate_video_script(trend)
        title_tags = generate_title_and_tags(trend)
        print(f"Script: {script}")
        print(f"SEO Title/Tags: {title_tags}")
        images = fetch_images(trend, num=3)
        print(f"Images fetched: {images}")
        # Compose video (stub: image paths & script as caption)
        output_video = os.path.join("data", "videos", f"{trend[:30]}.mp4")
        #compose_video(script, images, audio_path=None, output_path=output_video)
        print(f"Video would be saved as: {output_video}")
        #upload_video(output_video, title, desc, tags, email, password)
        #stats = fetch_video_analytics(video_id, credentials)
        break

if __name__ == "__main__":
    main()

