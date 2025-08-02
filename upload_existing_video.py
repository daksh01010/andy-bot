#!/usr/bin/env python3
"""
Upload an existing video file to YouTube
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from utils.logger import Logger
from utils.google_auth import GoogleAuth, YOUTUBE_SCOPES
from googleapiclient.http import MediaFileUpload
from config.config import config

def upload_video_to_youtube(video_path, title, description):
    """Upload a video file directly to YouTube"""
    logger = Logger("YouTubeUpload")
    
    if not os.path.exists(video_path):
        logger.error(f"Video file not found: {video_path}")
        return None
    
    # Get YouTube service
    credentials_path = config.google_credentials_path
    token_path = "token_youtube.json"
    
    auth = GoogleAuth(credentials_path, token_path, YOUTUBE_SCOPES)
    youtube_service = auth.build_service('youtube', 'v3')
    
    # Prepare video metadata
    video_body = {
        'snippet': {
            'title': title[:100],
            'description': description[:5000],
            'tags': ['AI', 'Automation', 'Shorts', 'Technology'],
            'categoryId': '28',  # Science & Technology
            'defaultLanguage': 'en',
            'defaultAudioLanguage': 'en'
        },
        'status': {
            'privacyStatus': 'public',
            'selfDeclaredMadeForKids': False
        }
    }
    
    # Upload the video
    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype='video/mp4')
    
    logger.info(f"Uploading to YouTube: '{title}'")
    insert_request = youtube_service.videos().insert(
        part=",".join(video_body.keys()),
        body=video_body,
        media_body=media
    )
    
    response = insert_request.execute()
    video_id = response['id']
    video_url = f"https://www.youtube.com/watch?v={video_id}"
    
    logger.success(f"Successfully uploaded to YouTube! URL: {video_url}")
    return video_url

if __name__ == "__main__":
    # Upload the existing video we created
    video_path = "untitled_video_finalTEMP_MPY_wvf_snd.mp4"
    title = "🤖 AI Automation Test - ANDY Agent in Action!"
    description = """🔥 This video was created completely automatically by ANDY, an AI agent!

✨ Features demonstrated:
• Automated video creation
• Stock footage integration
• Dynamic text overlays
• Professional video processing

🚀 The future of content creation is here!

#AI #Automation #ContentCreation #ANDY #Technology #Shorts"""
    
    print("🚀 Uploading video to YouTube...")
    result = upload_video_to_youtube(video_path, title, description)
    
    if result:
        print(f"✅ SUCCESS! Video uploaded: {result}")
    else:
        print("❌ Upload failed")
