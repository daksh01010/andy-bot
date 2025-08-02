#!/usr/bin/env python3
"""
Simple test script for blog posting functionality.
"""

import sys
import os
import json

# Add the current directory to Python path
sys.path.insert(0, os.getcwd())

try:
    from config.config import config
    from utils.logger import Logger
    from utils.google_auth import GoogleAuth, BLOGGER_SCOPES
    from googleapiclient.discovery import build
    
    def test_blog_posting():
        """Test blog posting to Blogger"""
        print("🧪 Testing Blog Posting...")
        print("=" * 40)
        
        logger = Logger("BlogTest")
        
        # Check if we have the required configuration
        if not config.blogger_blog_id:
            print("❌ BLOGGER_BLOG_ID not configured in .env file")
            return False
        
        print(f"✅ Blog ID configured: {config.blogger_blog_id}")
        
        # Check if credentials file exists
        credentials_file = "credentials.json"
        if not os.path.exists(credentials_file):
            print(f"❌ Credentials file '{credentials_file}' not found!")
            return False
        
        print("✅ Credentials file found")
        
        # Initialize Google Auth for Blogger
        token_file = "token_blogger.json"
        try:
            auth = GoogleAuth(credentials_file, token_file, BLOGGER_SCOPES)
            service = auth.build_service('blogger', 'v3')
            
            if not service:
                print("❌ Failed to authenticate with Google")
                return False
            
            print("✅ Successfully authenticated with Google")
            
            # Create a test blog post
            test_title = "🤖 Test Blog Post from ANDY Agent"
            test_content = """
            <h2>Welcome to ANDY's Blog!</h2>
            <p>This is a test post created by ANDY, your AI automation agent.</p>
            
            <h3>What is ANDY?</h3>
            <p>ANDY is an intelligent automation agent that can:</p>
            <ul>
                <li>Generate high-quality content using AI</li>
                <li>Create and upload videos to YouTube</li>
                <li>Post automatically to blogs</li>
                <li>Handle multi-platform content distribution</li>
            </ul>
            
            <p><strong>This post was automatically generated and posted by ANDY!</strong></p>
            
            <p>🚀 Stay tuned for more automated content!</p>
            """
            
            body = {
                "title": test_title,
                "content": test_content,
                "labels": ["ANDY", "AI", "Automation", "Test"]
            }
            
            print("📝 Creating blog post...")
            posts = service.posts()
            insert_request = posts.insert(blogId=config.blogger_blog_id, body=body, isDraft=False)
            post = insert_request.execute()
            
            post_url = post['url']
            print(f"✅ SUCCESS! Blog post created: {post_url}")
            
            return True
            
        except Exception as e:
            print(f"❌ Error during blog posting: {e}")
            return False
    
    if __name__ == "__main__":
        success = test_blog_posting()
        if success:
            print("\n🎉 Blog posting test completed successfully!")
        else:
            print("\n❌ Blog posting test failed.")
        
        sys.exit(0 if success else 1)

except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Please ensure all required modules are installed and paths are correct.")
    sys.exit(1)
