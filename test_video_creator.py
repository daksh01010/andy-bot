#!/usr/bin/env python3
"""
Simple test script for the viral video creator
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from tools.ai_video_creator import AIVideoCreator
from utils.logger import Logger

def test_video_creation():
    logger = Logger("VideoTest")
    creator = AIVideoCreator(logger)
    
    # Test with a very simple script to conserve memory
    script_details = {
        'seo_title': 'Simple AI Test',
        'video_script': 'AI is cool.',
        'visual_plan': ['AI', 'Tech']
    }
    
    print("🚀 Starting viral video creation test...")
    video_path = creator.create_video_from_script(script_details)
    
    if video_path:
        print(f"✅ SUCCESS! Video created at: {video_path}")
        print(f"📁 Check the file: {os.path.abspath(video_path)}")
    else:
        print("❌ Video creation failed")

if __name__ == "__main__":
    test_video_creation()
