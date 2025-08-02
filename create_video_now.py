#!/usr/bin/env python3
"""
Create a video immediately using ANDY-Agent's built-in capabilities
This uses Pexels stock footage + AI text overlays (no external AI needed)
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from tools.ai_video_creator import AIVideoCreator
from utils.logger import Logger
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def create_video_with_builtin_tools():
    """Create a video using ANDY-Agent's built-in video creation tools"""
    
    print("🎬 Creating Video with ANDY-Agent Built-in Tools...")
    print("=" * 50)
    
    # Initialize logger and video creator
    logger = Logger()
    video_creator = AIVideoCreator(logger)
    
    # Create a sample script (like what would come from content generation)
    sample_script = {
        "seo_title": "Amazing AI Technology 2025",
        "seo_description": "Discover the incredible world of AI technology and how it's revolutionizing everything we know. From cutting-edge innovations to real-world applications, this video explores the amazing possibilities ahead.",
        "video_script": "🔥 You won't believe what AI can do in 2025! From autonomous cars to AI assistants, technology is advancing at lightning speed. The future is here and it's incredible! Don't forget to subscribe for more amazing tech content!",
        "visual_plan": [
            "AI Technology Revolution",
            "Futuristic Cityscape", 
            "Robot and Human Interaction",
            "Digital Innovation",
            "Tech Startup Success",
            "Future Computing"
        ],
        "hashtags": ["#AI", "#Technology", "#Innovation", "#Future", "#Tech2025", "#Automation"]
    }
    
    print(f"📝 Title: {sample_script['seo_title']}")
    print(f"🎯 Script: {sample_script['video_script'][:100]}...")
    print("🔄 Creating video with dynamic visuals and voiceover...")
    print()
    
    try:
        # Create the video
        video_path = video_creator.create_video_from_script(sample_script)
        
        if video_path and os.path.exists(video_path):
            file_size = os.path.getsize(video_path) / (1024 * 1024)  # MB
            print(f"✅ Video created successfully!")
            print(f"📁 Video saved at: {video_path}")
            print(f"📏 File size: {file_size:.2f} MB")
            
            # Check if it's a real video file
            if file_size > 1:  # Should be at least 1MB for a real video
                print("🎉 SUCCESS: Your video is ready to watch!")
                return video_path
            else:
                print("⚠️  Warning: Video file seems too small")
                return video_path
        else:
            print("❌ Video creation failed")
            return None
            
    except Exception as e:
        print(f"❌ Error during video creation: {e}")
        logger.error(f"Video creation error: {e}", exc_info=True)
        return None

def main():
    print("🤖 ANDY-Agent Built-in Video Creator")
    print("🎨 Uses: Pexels Stock Footage + Dynamic Text + AI Voiceover")
    print("=" * 60)
    
    video_path = create_video_with_builtin_tools()
    
    if video_path:
        print(f"\n🎬 Your video is ready!")
        print(f"📂 Location: {os.path.abspath(video_path)}")
        print(f"💡 You can now upload this to YouTube or any platform!")
    else:
        print("\n😞 Video creation failed.")
        print("💡 Check the logs above for more details.")

if __name__ == "__main__":
    main()
