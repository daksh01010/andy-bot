#!/usr/bin/env python3
"""
Upload all generated videos to YouTube one by one
"""

import sys
import os
import time
sys.path.insert(0, os.getcwd())

from utils.logger import Logger
from utils.google_auth import GoogleAuth, YOUTUBE_SCOPES
from googleapiclient.http import MediaFileUpload
from config.config import config

def upload_video_to_youtube(video_path, title, description, tags):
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
            'tags': tags,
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
    print(f"🎬 Uploading: {title}")
    
    try:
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
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        return None

def main():
    print("🚀 ANDY-Agent: Batch YouTube Upload")
    print("=" * 50)
    
    # Define video metadata for each video
    videos_to_upload = [
        {
            'file': 'generated_videos/AI_Automation_is_Amazing.mp4',
            'title': '🤖 AI Automation is Amazing! - Future of Technology',
            'description': '''🔥 Discover the incredible world of AI automation!

✨ This video showcases:
• How AI is revolutionizing automation
• The amazing capabilities of modern AI systems
• Real-world applications changing our daily lives

🚀 Created completely automatically by ANDY, an autonomous AI video creation agent!

🎯 Features demonstrated:
• Automated content generation
• Professional video editing
• Smart scheduling and posting
• Advanced AI technologies

#AI #Automation #Technology #Future #MachineLearning #Innovation #ANDY #Shorts''',
            'tags': ['AI', 'Automation', 'Technology', 'Future', 'Innovation', 'MachineLearning', 'Shorts']
        },
        {
            'file': 'generated_videos/untitled_video_final_video.mp4',
            'title': '🎯 Untitled AI Video - Pure Technology Magic',
            'description': '''💯 Experience the magic of AI-generated content!

⚡ This experimental video demonstrates:
• Cutting-edge AI video creation
• Automated visual effects
• Smart content generation
• Professional video composition

🤖 100% Created by ANDY AI Agent:
• No human intervention required
• Fully autonomous production pipeline
• Advanced AI algorithms at work
• Next-generation content creation

🔥 The future of content creation is here!

#AI #VideoCreation #Automation #Technology #Innovation #ANDY #ContentCreation #Shorts''',
            'tags': ['AI', 'VideoCreation', 'Automation', 'Technology', 'Innovation', 'ContentCreation', 'Shorts']
        }
    ]
    
    uploaded_videos = []
    
    for i, video_info in enumerate(videos_to_upload, 1):
        print(f"\n📹 Video {i}/{len(videos_to_upload)}")
        print(f"File: {video_info['file']}")
        
        result = upload_video_to_youtube(
            video_info['file'],
            video_info['title'],
            video_info['description'],
            video_info['tags']
        )
        
        if result:
            print(f"✅ SUCCESS! Video {i} uploaded: {result}")
            uploaded_videos.append(result)
            
            # Delete the video file after successful upload
            try:
                os.remove(video_info['file'])
                print(f"🗑️ Deleted local file: {video_info['file']}")
            except Exception as e:
                print(f"⚠️ Could not delete file: {e}")
        else:
            print(f"❌ FAILED! Video {i} upload failed")
        
        # Wait between uploads to avoid rate limits
        if i < len(videos_to_upload):
            print("⏳ Waiting 30 seconds before next upload...")
            time.sleep(30)
    
    print("\n" + "=" * 50)
    print("🎉 BATCH UPLOAD COMPLETE!")
    print(f"✅ Successfully uploaded: {len(uploaded_videos)} videos")
    
    if uploaded_videos:
        print("\n📺 Uploaded Videos:")
        for i, url in enumerate(uploaded_videos, 1):
            print(f"{i}. {url}")
    
    return len(uploaded_videos) > 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
