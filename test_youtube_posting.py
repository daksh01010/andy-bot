#!/usr/bin/env python3
"""
Test script for YouTube posting functionality.
This script tests if ANDY can successfully create a video and upload it to YouTube.
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from agents.poster.poster import Poster
from utils.logger import Logger
from dashboard.dashboard import Dashboard

def test_youtube_posting():
    """Test posting a sample video to YouTube"""
    print("🧪 Testing YouTube video posting...")
    print("=" * 50)
    
    # Initialize components
    logger = Logger("YouTubeTest")
    dashboard = Dashboard()
    poster = Poster(logger, dashboard)
    
    # Sample content to post
    test_content = {
        'platform': 'youtube',
        'type': 'short_video',
        'topic': 'Test YouTube Short from ANDY',
        'content': {
            'seo_title': 'AI Test - Simple & Fast',
            'video_script': 'AI is fast and simple.',
            'visual_plan': ['AI', 'Fast', 'Simple'],
            'seo_description': 'Testing AI video creation.',
            'hashtags': ['AI', 'Test']
        }
    }
    
    print("🎬 Attempting to create and upload video to YouTube...")
    result = poster.post_content(test_content)
    
    if result['status'] == 'Success':
        print("✅ SUCCESS! Video uploaded successfully!")
        print(f"🔗 YouTube video URL: {result['link']}")
        print("\n🎉 YouTube posting is working correctly!")
        return True
    else:
        print(f"❌ FAILED: {result.get('error', 'Unknown error')}")
        print("\n🔧 Please check your setup and try again.")
        return False

def main():
    print("🤖 ANDY YouTube Posting Test")
    print("=" * 50)
    
    success = test_youtube_posting()
    
    if success:
        print("\n✨ YouTube posting test completed successfully!")
        print("ANDY is now ready to post videos to your YouTube channel automatically.")
    else:
        print("\n❌ YouTube posting test failed.")
        print("Please ensure you have:")
        print("1. Set up Google credentials with YouTube API access")
        print("2. Your YouTube channel is properly configured")
        print("3. The necessary permissions are granted")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
