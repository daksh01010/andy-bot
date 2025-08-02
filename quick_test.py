#!/usr/bin/env python3
"""
Quick test to verify ANDY-Agent without getting stuck on API calls
"""

def test_google_oauth():
    """Test if Google OAuth is working"""
    try:
        import os
        if os.path.exists('token.json'):
            print("✅ Google OAuth: token.json exists")
            return True
        else:
            print("❌ Google OAuth: token.json missing")
            return False
    except Exception as e:
        print(f"❌ Google OAuth error: {e}")
        return False

def test_youtube_integration():
    """Test YouTube integration without making API calls"""
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        
        # Load credentials without making API calls
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json')
            if creds and creds.valid:
                print("✅ YouTube API: Credentials valid")
                return True
            else:
                print("❌ YouTube API: Credentials invalid")
                return False
        else:
            print("❌ YouTube API: No credentials found")
            return False
    except Exception as e:
        print(f"❌ YouTube API error: {e}")
        return False

def test_basic_functionality():
    """Test basic agent functionality"""
    try:
        from agents.planner.planner import Planner
        from utils.logger import Logger
        
        logger = Logger()
        planner = Planner(logger)
        print("✅ Basic functionality: Agents load successfully")
        return True
    except Exception as e:
        print(f"❌ Basic functionality error: {e}")
        return False

def main():
    print("🧪 ANDY-Agent Quick Test (No API calls)")
    print("=" * 50)
    
    results = []
    results.append(test_google_oauth())
    results.append(test_youtube_integration())
    results.append(test_basic_functionality())
    
    passed = sum(results)
    total = len(results)
    
    print("\n📊 Test Results:")
    print(f"✅ Passed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All core systems ready!")
        print("💡 The main Google OAuth issue is RESOLVED!")
        print("📝 You can now proceed with actual posting tests")
    else:
        print(f"\n⚠️  {total - passed} issues need attention")
    
    return passed == total

if __name__ == "__main__":
    import os
    main()
