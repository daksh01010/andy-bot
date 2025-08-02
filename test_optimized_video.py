#!/usr/bin/env python3
"""
Test optimized video creation
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from tools.ai_video_creator import AIVideoCreator
from utils.logger import Logger

def test_simple_video():
    """Create a simple test video to verify optimization"""
    print("🎬 Testing Optimized Video Creation")
    print("=" * 50)
    
    logger = Logger("OptimizedTest")
    creator = AIVideoCreator(logger)
    
    # Longer script to ensure 15+ seconds
    script_details = {
        'seo_title': 'AI Technology Revolution',
        'video_script': 'Artificial Intelligence is transforming our world in incredible ways. From smart assistants to autonomous vehicles, AI is revolutionizing every industry. Machine learning algorithms are making breakthroughs in healthcare, education, and entertainment. The future is powered by artificial intelligence and its amazing capabilities.',
        'visual_plan': ['Technology', 'Innovation'],
        'seo_description': 'Testing optimized AI video creation with proper duration.',
        'hashtags': ['AI', 'Technology', 'Innovation']
    }
    
    print("🚀 Starting video creation...")
    video_path = creator.create_video_from_script(script_details)
    
    if video_path and os.path.exists(video_path):
        file_size = os.path.getsize(video_path) / (1024 * 1024)
        print(f"✅ SUCCESS! Video created: {video_path}")
        print(f"📦 File size: {file_size:.1f} MB")
        return video_path
    else:
        print("❌ FAILED! Video creation unsuccessful")
        return None

if __name__ == "__main__":
    result = test_simple_video()
    sys.exit(0 if result else 1)
