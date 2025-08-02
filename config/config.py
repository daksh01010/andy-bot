import os
from dataclasses import dataclass, field
from typing import List, Dict, Any
from dotenv import load_dotenv

# Load environment variables from the .env file
load_dotenv()

@dataclass
class Config:
    """
    Master configuration class for the AI Video Content Creator with monetization features.
    """
    # --- Core API Keys ---
    openai_api_key: str = os.getenv('OPENAI_API_KEY')
    google_api_key: str = os.getenv('GOOGLE_API_KEY')
    gemini_api_key: str = os.getenv('GEMINI_API_KEY')
    anthropic_api_key: str = os.getenv('ANTHROPIC_API_KEY')
    huggingface_api_key: str = os.getenv('HUGGINGFACE_API_KEY')
    replicate_api_key: str = os.getenv('REPLICATE_API_KEY')
    stability_api_key: str = os.getenv('STABILITY_API_KEY')

    # --- YouTube API ---
    youtube_api_key: str = os.getenv('YOUTUBE_API_KEY')
    youtube_channel_id: str = os.getenv('YOUTUBE_CHANNEL_ID')
    google_credentials_path: str = os.getenv('GOOGLE_CREDENTIALS_PATH')
    youtube_category_id: str = os.getenv('YOUTUBE_CATEGORY_ID', '28') # Default: Science & Technology

    # --- Social Media APIs ---
    twitter_api_key: str = os.getenv('TWITTER_API_KEY')
    twitter_api_secret_key: str = os.getenv('TWITTER_API_SECRET_KEY')
    twitter_access_token: str = os.getenv('TWITTER_ACCESS_TOKEN')
    twitter_access_token_secret: str = os.getenv('TWITTER_ACCESS_TOKEN_SECRET')
    
    # Instagram
    instagram_access_token: str = os.getenv('INSTAGRAM_ACCESS_TOKEN')
    instagram_business_account_id: str = os.getenv('INSTAGRAM_BUSINESS_ACCOUNT_ID')
    
    # TikTok
    tiktok_api_key: str = os.getenv('TIKTOK_API_KEY')
    tiktok_access_token: str = os.getenv('TIKTOK_ACCESS_TOKEN')
    
    # Blogger
    blogger_api_key: str = os.getenv('BLOGGER_API_KEY')
    blogger_blog_id: str = os.getenv('BLOGGER_BLOG_ID')

    # --- External Services ---
    elevenlabs_api_key: str = os.getenv('ELEVENLABS_API_KEY')
    runwayml_api_key: str = os.getenv('RUNWAYML_API_KEY')
    pexels_api_key: str = os.getenv('PEXELS_API_KEY')
    unsplash_access_key: str = os.getenv('UNSPLASH_ACCESS_KEY')
    huggingface_api_key: str = os.getenv('HUGGINGFACE_API_KEY')

    # --- Agent Behavior ---
    agent_niche: str = os.getenv('AGENT_NICHE', 'AI Technology')
    video_language: str = os.getenv('VIDEO_LANGUAGE', 'en-US')
    trends_country: str = os.getenv('TRENDS_COUNTRY', 'US')

    # --- Logging ---
    log_level: str = os.getenv('LOG_LEVEL', 'INFO')
    debug_mode: bool = os.getenv('DEBUG_MODE', 'False').lower() in ('true', '1')

    def get_monetization_config(self) -> Dict[str, Any]:
        """
        Returns monetization configuration including affiliate links.
        """
        return {
            "affiliate_links": {
                "ai": [
                    {"text": "Best AI Tools Course", "url": "https://example.com/ai-course?ref=andy"},
                    {"text": "AI Automation Software", "url": "https://example.com/ai-tools?ref=andy"}
                ],
                "technology": [
                    {"text": "Tech Gadgets on Amazon", "url": "https://amazon.com/tech?tag=andy-20"},
                    {"text": "Programming Courses", "url": "https://udemy.com/courses?ref=andy"}
                ],
                "general": [
                    {"text": "Web Hosting (Bluehost)", "url": "https://bluehost.com?ref=andy"},
                    {"text": "VPN Service", "url": "https://nordvpn.com?ref=andy"}
                ]
            },
            "sponsors": {
                "active_deals": [
                    {"company": "TechCorp", "message": "This video is sponsored by TechCorp - get 20% off with code ANDY20"}
                ]
            }
        }
    
    def get_platform_configs(self) -> Dict[str, Any]:
        """
        Returns platform-specific configurations.
        """
        return {
            "youtube": {
                "enabled": bool(self.youtube_api_key and self.youtube_channel_id),
                "api_key": self.youtube_api_key,
                "channel_id": self.youtube_channel_id,
                "category_id": self.youtube_category_id
            },
            "twitter": {
                "enabled": bool(self.twitter_api_key and self.twitter_api_secret_key),
                "api_key": self.twitter_api_key,
                "api_secret": self.twitter_api_secret_key,
                "access_token": self.twitter_access_token,
                "access_token_secret": self.twitter_access_token_secret
            },
            "instagram": {
                "enabled": bool(self.instagram_access_token and self.instagram_business_account_id),
                "access_token": self.instagram_access_token,
                "business_account_id": self.instagram_business_account_id
            },
            "tiktok": {
                "enabled": bool(self.tiktok_api_key and self.tiktok_access_token),
                "api_key": self.tiktok_api_key,
                "access_token": self.tiktok_access_token
            },
            "blogger": {
                "enabled": bool(self.blogger_api_key and self.blogger_blog_id),
                "api_key": self.blogger_api_key,
                "blog_id": self.blogger_blog_id
            }
        }

    def validate(self) -> List[str]:
        """
        Validates that all essential configuration variables are set.
        Returns a list of error messages for missing configurations.
        """
        errors = []
        required_fields = [
            'openai_api_key', 'youtube_channel_id', 'google_credentials_path'
        ]

        for field_name in required_fields:
            if not getattr(self, field_name):
                errors.append(f"Missing required configuration: {field_name.upper()}")
        
        if self.twitter_api_key and not all([self.twitter_api_secret_key, self.twitter_access_token, self.twitter_access_token_secret]):
            errors.append("Incomplete Twitter API credentials. All four keys are required.")

        return errors

# Global config instance to be used across the application
config = Config()
