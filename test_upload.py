#!/usr/bin/env python3

import os
import sys
sys.path.insert(0, os.getcwd())

from config.config import config
from utils.google_auth import GoogleAuth, YOUTUBE_SCOPES
from utils.logger import Logger
from googleapiclient.http import MediaFileUpload

def upload_video_to_youtube():
    """Test uploading a video to YouTube"""
    logger = Logger("VideoUploadTest")
    
    # Check if we have a video to upload
    video_path = "generated_videos/ai_technology_revolution_final.mp4"
    if not os.path.exists(video_path):
        logger.error(f"Video file not found: {video_path}")
        return False
    
    logger.info(f"Found video file: {video_path} ({os.path.getsize(video_path) / (1024*1024):.1f} MB)")
    
    # Authenticate with YouTube
    credentials_path = config.google_credentials_path
    token_path = "token_youtube.json"
    
    if not credentials_path or not os.path.exists(credentials_path):
        logger.error(f"Google credentials not found: {credentials_path}")
        return False
    
    try:
        auth = GoogleAuth(credentials_path, token_path, YOUTUBE_SCOPES)
        youtube_service = auth.build_service('youtube', 'v3')
        logger.success("Authenticated with YouTube API")
    except Exception as e:
        logger.error(f"Authentication failed: {e}")
        return False
    
    # Prepare video metadata
    title = "AI Technology Revolution - Automated Video Upload Test"
    description = """This is an AI-generated video created by ANDY Agent, showcasing the latest in AI and automation technology.

🤖 Created automatically using:
- AI script generation
- Automated video editing
- TTS voiceover
- Dynamic visual effects

#AI #Technology #Automation #AIAgent #YouTubeShorts"""
    
    tags = ["AI", "Technology", "Automation", "Artificial Intelligence", "Machine Learning", "Future Tech"]
    
    video_body = {
        'snippet': {
            'title': title[:100],  # YouTube title limit
            'description': description[:5000],  # YouTube description limit
            'tags': tags,
            'categoryId': '28',  # Science & Technology
            'defaultLanguage': 'en',
            'defaultAudioLanguage': 'en'
        },
        'status': {
            'privacyStatus': 'public',  # Change to 'unlisted' or 'private' if needed
            'selfDeclaredMadeForKids': False
        }
    }
    
    # Upload the video
    try:
        logger.info("Starting video upload to YouTube...")
        media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype='video/mp4')
        
        insert_request = youtube_service.videos().insert(
            part=",".join(video_body.keys()),
            body=video_body,
            media_body=media
        )
        
        response = insert_request.execute()
        video_id = response['id']
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        
        logger.success(f"Video uploaded successfully!")
        logger.info(f"Video ID: {video_id}")
        logger.info(f"Video URL: {video_url}")
        logger.info(f"Title: {title}")
        
        return True
        
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        return False

if __name__ == "__main__":
    success = upload_video_to_youtube()
    if success:
        print("\n✅ Upload completed successfully!")
    else:
        print("\n❌ Upload failed. Check the logs for details.")
