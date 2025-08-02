import os
import sys
sys.path.insert(0, os.getcwd())

from utils.logger import Logger
from utils.google_auth import GoogleAuth, YOUTUBE_SCOPES
from dashboard.dashboard import Dashboard
from config.config import config
from googleapiclient.http import MediaFileUpload

def upload_existing_video():
    """Upload an existing video file directly to YouTube without recreating it."""
    logger = Logger("DirectYouTubeUpload")
    
    video_path = 'generated_videos/ai_revolution_2024_enhanced.mp4'
    
    if not os.path.exists(video_path):
        print(f"❌ Video file does not exist: {video_path}")
        return False
    
    print(f"📹 Found video file: {video_path}")
    print(f"📦 File size: {os.path.getsize(video_path) / (1024*1024):.2f} MB")
    
    # Get YouTube service
    try:
        credentials_path = config.google_credentials_path
        token_path = "token_youtube.json"
        
        if not credentials_path or not os.path.exists(credentials_path):
            logger.error(f"Google credentials not found: {credentials_path}")
            return False
            
        logger.info("Authenticating with Google/YouTube API...")
        auth = GoogleAuth(credentials_path, token_path, YOUTUBE_SCOPES)
        youtube_service = auth.build_service('youtube', 'v3')
        
        if not youtube_service:
            logger.error("Failed to authenticate with YouTube API")
            return False
            
        # Prepare video metadata
        title = "AI Revolution 2024 - Enhanced ANDY Creation"
        description = "Experience the future of AI technology with this enhanced video created by ANDY AI agent! Featuring dynamic gradients, animated text, smooth transitions, and professional storytelling. The AI revolution is here and it's transforming everything!"
        tags = ['AI', 'Revolution', '2024', 'Technology', 'Future', 'ANDY', 'Enhanced', 'Automation']
        
        video_body = {
            'snippet': {
                'title': title[:100],  # YouTube title limit
                'description': description[:5000],  # YouTube description limit
                'tags': tags,
                'categoryId': config.youtube_category_id or '28',  # Science & Technology
                'defaultLanguage': config.video_language or 'en',
                'defaultAudioLanguage': config.video_language or 'en'
            },
            'status': {
                'privacyStatus': 'public',
                'selfDeclaredMadeForKids': False
            }
        }
        
        # Create media upload object
        media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype='video/mp4')
        
        logger.info(f"🚀 Starting upload to YouTube: '{title}'")
        print(f"📺 Uploading to YouTube...")
        
        # Execute upload
        insert_request = youtube_service.videos().insert(
            part=",".join(video_body.keys()),
            body=video_body,
            media_body=media
        )
        
        response = insert_request.execute()
        video_id = response['id']
        video_url = f"https://www.youtube.com/watch?v={video_id}"
        
        logger.success(f"🎉 Successfully uploaded to YouTube!")
        print(f"✅ Upload successful!")
        print(f"🔗 YouTube URL: {video_url}")
        print(f"🆔 Video ID: {video_id}")
        
        return True
        
    except Exception as e:
        logger.error(f"Failed to upload video: {e}", exc_info=True)
        print(f"❌ Upload failed: {e}")
        return False

if __name__ == "__main__":
    success = upload_existing_video()
    if success:
        print("\n🎉 Video upload completed successfully!")
    else:
        print("\n❌ Video upload failed.")
    sys.exit(0 if success else 1)

