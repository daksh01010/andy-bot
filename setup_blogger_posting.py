#!/usr/bin/env python3
"""
Setup script for Google Blogger posting functionality.
This script helps you set up OAuth 2.0 credentials for posting to Blogger.
"""

import os
import json
from googleapiclient.discovery import build
from utils.google_auth import GoogleAuth, BLOGGER_SCOPES

def main():
    print("🚀 Setting up Blogger posting for ANDY...")
    print("=" * 50)
    
    # Check if credentials.json exists
    credentials_file = "credentials.json"
    if not os.path.exists(credentials_file):
        print(f"❌ Credentials file '{credentials_file}' not found!")
        print("\n📋 To set up Blogger posting, you need to:")
        print("1. Go to the Google Cloud Console: https://console.cloud.google.com/")
        print("2. Create a new project or select an existing one")
        print("3. Enable the Blogger API v3")
        print("4. Go to 'Credentials' → 'Create Credentials' → 'OAuth 2.0 Client IDs'")
        print("5. Choose 'Desktop application' as the application type")
        print("6. Download the JSON file and save it as 'credentials.json' in this directory")
        print("\n💡 After setting up the credentials file, run this script again.")
        return False
    
    print(f"✅ Found credentials file: {credentials_file}")
    
    # Initialize Google Auth
    token_file = "token_blogger.json"
    auth = GoogleAuth(credentials_file, token_file, BLOGGER_SCOPES)
    
    print("🔐 Authenticating with Google...")
    service = auth.build_service('blogger', 'v3')
    
    if not service:
        print("❌ Failed to authenticate with Google. Please check your credentials.")
        return False
    
    print("✅ Successfully authenticated with Google!")
    
    # Test by listing blogs
    try:
        print("📋 Fetching your Blogger blogs...")
        request = service.blogs().listByUser(userId='self')
        blogs = request.execute()
        
        if 'items' in blogs:
            print(f"✅ Found {len(blogs['items'])} blog(s):")
            for i, blog in enumerate(blogs['items'], 1):
                print(f"  {i}. {blog['name']} - ID: {blog['id']}")
                print(f"     URL: {blog['url']}")
                
            print(f"\n💡 Update your .env file with one of these Blog IDs:")
            print(f"   BLOGGER_BLOG_ID={blogs['items'][0]['id']}")
        else:
            print("⚠️  No blogs found. You may need to create a blog at https://blogger.com first.")
    
    except Exception as e:
        print(f"❌ Error fetching blogs: {e}")
        return False
    
    print("\n🎉 Setup complete! You can now post to Blogger.")
    return True

if __name__ == "__main__":
    success = main()
    if success:
        print("\n✨ Next steps:")
        print("1. Update your .env file with the correct BLOGGER_BLOG_ID")
        print("2. Run 'python main.py' to start ANDY with Blogger posting enabled")
    else:
        print("\n🔧 Please complete the setup steps above and try again.")
