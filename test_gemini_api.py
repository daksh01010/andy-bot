"""Simple test to verify Gemini API functionality"""

from agents.content_writer.content_writer import ContentWriter
from utils.logger import Logger
import sys

def test_gemini_api():
    """Test the Gemini API with a simple task"""
    logger = Logger("TestGemini")
    content_writer = ContentWriter(logger)
    
    # Simple test task
    test_task = {
        'type': 'blog_post',
        'topic': 'AI in 2025',
        'platform': 'test'
    }
    
    print("Testing Gemini API with a simple content generation...")
    result = content_writer.create_content(test_task)
    
    if 'error' in result.get('content', {}):
        print(f"❌ ERROR: {result['content']['error']}")
        return False
    else:
        print("✅ SUCCESS: Content generated successfully!")
        print(f"Content keys: {list(result['content'].keys())}")
        return True

if __name__ == "__main__":
    success = test_gemini_api()
    sys.exit(0 if success else 1)
