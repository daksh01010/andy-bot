#!/usr/bin/env python3
"""
Test script for Blogger posting functionality.
This script tests if ANDY can successfully post to Blogger.
"""

from agents.poster.poster import Poster
from utils.logger import Logger
from dashboard.dashboard import Dashboard
import sys

def test_blogger_posting():
    """Test posting a sample blog post to Blogger"""
    print("🧪 Testing Blogger posting...")
    print("=" * 40)
    
    # Initialize components
    logger = Logger("BloggerTest")
    dashboard = Dashboard()
    poster = Poster(logger, dashboard)
    
    # Sample content to post
    test_content = {
        'platform': 'blogger',
        'type': 'blog_post',
        'topic': 'Test Blog Post from ANDY',
        'content': {
            'title': 'Hello from ANDY! 🤖',
            'body_html': '''
            <h2>Welcome to ANDY's First Blog Post!</h2>
            <p>This is a test post created by ANDY, your AI automation agent.</p>
            
            <h3>What is ANDY?</h3>
            <p>ANDY is an intelligent automation agent that can:</p>
            <ul>
                <li>Generate high-quality content using AI</li>
                <li>Post automatically to multiple platforms</li>
                <li>Plan and schedule content creation</li>
                <li>Handle social media automation</li>
            </ul>
            
            <h3>Features</h3>
            <p>Some of ANDY's key features include:</p>
            <ul>
                <li><strong>AI Content Generation:</strong> Using Google Gemini for creative content</li>
                <li><strong>Multi-Platform Support:</strong> Blogger, YouTube, and more</li>
                <li><strong>Automated Scheduling:</strong> Smart task planning and execution</li>
                <li><strong>Error Handling:</strong> Robust error recovery and logging</li>
            </ul>
            
            <p><em>This post was automatically generated and posted by ANDY on behalf of its user.</em></p>
            
            <p>Stay tuned for more automated content! 🚀</p>
            ''',
            'meta_description': 'Test blog post created by ANDY AI automation agent',
            'keywords': ['ANDY', 'AI automation', 'blog posting', 'artificial intelligence']
        }
    }
    
    print("📝 Attempting to post to Blogger...")
    result = poster.post_content(test_content)
    
    if result['status'] == 'Success':
        print("✅ SUCCESS! Blog post created successfully!")
        print(f"🔗 Blog post URL: {result['link']}")
        print("\n🎉 Blogger posting is working correctly!")
        return True
    else:
        print(f"❌ FAILED: {result.get('error', 'Unknown error')}")
        print("\n🔧 Please check your setup and try again.")
        return False

def main():
    print("🤖 ANDY Blogger Posting Test")
    print("=" * 50)
    
    success = test_blogger_posting()
    
    if success:
        print("\n✨ Blogger posting test completed successfully!")
        print("ANDY is now ready to post to your Blogger blog automatically.")
    else:
        print("\n❌ Blogger posting test failed.")
        print("Please ensure you have:")
        print("1. Set up Google credentials (run setup_blogger_posting.py)")
        print("2. Updated your .env file with the correct BLOGGER_BLOG_ID")
        print("3. Authenticated with Google (token files should be created)")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
