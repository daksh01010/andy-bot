#!/usr/bin/env python3
"""
Video Generation Script using Hugging Face
This script will generate an AI video using the free Hugging Face API
"""

import sys
import os
sys.path.insert(0, os.getcwd())

from tools.free_video_generators import FreeVideoGenerator
from utils.logger import Logger
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def generate_video_with_hf():
    """Generate a video using Hugging Face API"""
    
    print("🎬 Starting AI Video Generation with Hugging Face...")
    
    # Initialize logger and generator
    logger = Logger()
    generator = FreeVideoGenerator(logger)
    
    # Video prompt - you can customize this
    prompt = "A futuristic city with flying cars at sunset, cinematic view, high quality"
    
    print(f"📝 Prompt: {prompt}")
    print("🔄 Generating video... This may take a few minutes...")
    
    try:
        # Generate video using Hugging Face
        video_path = generator.generate_with_huggingface(prompt)
        
        if video_path and os.path.exists(video_path):
            print(f"✅ Video generated successfully!")
            print(f"📁 Video saved at: {video_path}")
            print(f"📏 File size: {os.path.getsize(video_path) / (1024*1024):.2f} MB")
            return video_path
        else:
            print("❌ Video generation failed")
            return None
            
    except Exception as e:
        print(f"❌ Error during video generation: {e}")
        return None

def test_hf_api():
    """Test if Hugging Face API is working"""
    api_key = os.getenv('HUGGINGFACE_API_KEY')
    
    if not api_key:
        print("❌ HUGGINGFACE_API_KEY not found in environment variables")
        return False
    
    print(f"🔑 API Key found: {api_key[:10]}...")
    
    # Test API connection
    headers = {"Authorization": f"Bearer {api_key}"}
    test_url = "https://api-inference.huggingface.co/models/Wan-AI/Wan2.1-T2V-1.3B"
    
    try:
        response = requests.get(test_url, headers=headers, timeout=10)
        if response.status_code == 200:
            print("✅ Hugging Face API connection successful")
            return True
        else:
            print(f"⚠️ API response: {response.status_code}")
            return True  # Model might be loading
    except Exception as e:
        print(f"❌ API connection failed: {e}")
        return False

if __name__ == "__main__":
    print("🤖 ANDY-Agent Video Generator")
    print("=" * 40)
    
    # Test API first
    if test_hf_api():
        # Generate the video
        video_path = generate_video_with_hf()
        
        if video_path:
            print("\n🎉 Video generation complete!")
            print(f"🎬 Your video is ready: {video_path}")
        else:
            print("\n😞 Video generation failed. Please check your API key and try again.")
    else:
        print("😞 Cannot connect to Hugging Face API. Please check your internet connection and API key.")
