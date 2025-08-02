#!/usr/bin/env python3
"""
Install Enhanced TTS Libraries for ANDY-Agent
This script will install Edge-TTS and pyttsx3 for better voice quality.
"""

import subprocess
import sys
import os

def install_package(package_name):
    """Install a Python package using pip."""
    try:
        print(f"📦 Installing {package_name}...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", package_name])
        print(f"✅ {package_name} installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install {package_name}: {e}")
        return False
    except Exception as e:
        print(f"❌ Unexpected error installing {package_name}: {e}")
        return False

def main():
    print("🚀 ANDY-Agent TTS Enhancement Setup")
    print("=" * 50)
    
    # List of TTS packages to install
    tts_packages = [
        "edge-tts",     # Microsoft Edge TTS (high quality, free)
        "pyttsx3",      # Local system TTS (offline)
        "pydub",        # Audio processing (for format conversion)
    ]
    
    successful_installs = []
    failed_installs = []
    
    for package in tts_packages:
        if install_package(package):
            successful_installs.append(package)
        else:
            failed_installs.append(package)
    
    print("\n" + "=" * 50)
    print("📋 Installation Summary:")
    
    if successful_installs:
        print(f"✅ Successfully installed: {', '.join(successful_installs)}")
    
    if failed_installs:
        print(f"❌ Failed to install: {', '.join(failed_installs)}")
        print("\n💡 Try installing manually:")
        for package in failed_installs:
            print(f"   python -m pip install {package}")
    
    if not failed_installs:
        print("\n🎉 All TTS enhancements installed successfully!")
        print("🎤 Your videos will now have much better voice quality!")
        print("\n🔄 TTS Priority Order:")
        print("   1. Edge-TTS (Microsoft, high quality)")  
        print("   2. pyttsx3 (Local system, offline)")
        print("   3. gTTS (Google, fallback)")
    
    print("\n🚀 Ready to create amazing videos with enhanced voices!")

if __name__ == "__main__":
    main()
