"""
Google API Credentials Setup Helper for ANDY-Agent

This script helps you set up Google API credentials for Blogger and YouTube posting.
Run this script to generate the required credentials files.
"""

import os
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Scopes required for our applications
SCOPES = [
    'https://www.googleapis.com/auth/blogger',
    'https://www.googleapis.com/auth/youtube.upload',
    'https://www.googleapis.com/auth/youtube'
]

def setup_credentials():
    """Set up Google API credentials"""
    print("🔧 ANDY-Agent Google API Setup")
    print("=" * 50)
    
    # Check if credentials.json exists
    if not os.path.exists('credentials.json'):
        print("❌ credentials.json not found!")
        print("\n📋 To set up Google API access:")
        print("1. Go to: https://console.cloud.google.com/")
        print("2. Create a new project or select existing one")
        print("3. Enable these APIs:")
        print("   - Blogger API v3")
        print("   - YouTube Data API v3")
        print("4. Go to 'Credentials' → 'Create Credentials' → 'OAuth 2.0 Client ID'")
        print("5. Choose 'Desktop Application'")
        print("6. Download the JSON file and save it as 'credentials.json' in this folder")
        print("\n🔄 Run this script again after adding credentials.json")
        return False
    
    print("✅ Found credentials.json")
    
    creds = None
    # Check if token.json exists (already authorized)
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # If there are no (valid) credentials available, request authorization
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("🔄 Refreshing expired credentials...")
            creds.refresh(Request())
        else:
            print("🌐 Opening browser for Google authorization...")
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
        print("✅ Credentials saved to token.json")
    
    # Test the credentials by getting user info
    try:
        # Test Blogger API
        blogger_service = build('blogger', 'v3', credentials=creds)
        blogs = blogger_service.blogs().listByUser(userId='self').execute()
        
        print(f"\n📝 Found {len(blogs.get('items', []))} Blogger blog(s):")
        for blog in blogs.get('items', []):
            print(f"   - {blog['name']}: {blog['id']}")
            
        # Test YouTube API
        youtube_service = build('youtube', 'v3', credentials=creds)
        channels = youtube_service.channels().list(part='snippet', mine=True).execute()
        
        print(f"\n📺 Found {len(channels.get('items', []))} YouTube channel(s):")
        for channel in channels.get('items', []):
            print(f"   - {channel['snippet']['title']}: {channel['id']}")
            
        print("\n🎉 Google API setup successful!")
        print("✅ You can now use real posting in your ANDY-Agent!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing APIs: {e}")
        return False

if __name__ == "__main__":
    setup_credentials()
