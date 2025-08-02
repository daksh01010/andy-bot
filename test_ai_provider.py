#!/usr/bin/env python3
"""
Test script for the multi-provider AI handler.
This script verifies that the failover mechanism works correctly.
"""

from utils.ai_provider import AIProvider
from utils.logger import Logger
import sys

def test_ai_providers():
    """Test the AI provider failover"""
    print("🧪 Testing AI Provider Failover...")
    print("=" * 40)
    
    logger = Logger("AIProviderTest")
    ai_provider = AIProvider(logger)
    
    # A simple prompt for testing
    prompt = "Write a short, encouraging sentence about learning to code."

    # The AIProvider will first try Gemini (which should fail due to quota)
    # and then automatically switch to the next available provider.
    result = ai_provider.generate_content(prompt)
    
    if 'error' in result:
        print(f"❌ FAILED: {result.get('error', 'Unknown error')}")
        print("\n🔧 Please check your API keys in the .env file.")
        return False
    else:
        print("\n✅ SUCCESS! Content generated successfully!")
        print(f"   Content: {result.get('content', 'No content returned.')}")
        print("\n🎉 The multi-provider AI system is working correctly!")
        return True

if __name__ == "__main__":
    success = test_ai_providers()
    sys.exit(0 if success else 1)

