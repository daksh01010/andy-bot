from utils.logger import Logger
from config.config import config
import random
from datetime import datetime
import re

class ContentOptimizer:
    """
    Advanced content optimizer for creating viral, monetizable content.
    """
    def __init__(self, logger: Logger):
        self.logger = logger
        
        # Viral content patterns and hooks
        self.viral_hooks = [
            "You won't believe what happened when",
            "This one simple trick will",
            "The secret that nobody wants you to know",
            "Why everyone is talking about",
            "The surprising truth about",
            "What happens next will blow your mind",
            "This changes everything about",
            "The shocking reality of",
            "Nobody expected this to happen",
            "This viral trend is taking over"
        ]
        
        self.engagement_triggers = [
            "Share if you agree!",
            "Comment your thoughts below!",
            "Tag someone who needs to see this!",
            "Double tap if this helped you!",
            "Save this for later!",
            "Which one are you? Let me know!",
            "Have you experienced this too?",
            "What's your take on this?",
            "This or that? Vote in comments!",
            "Rate this from 1-10!"
        ]
        
        self.monetization_phrases = [
            "Link in bio for more resources",
            "Check out the course mentioned in my bio",
            "Get the tools I use (affiliate link below)",
            "Use my code for 20% off",
            "Free resources in my bio!",
            "Full tutorial in my paid course",
            "Sponsored by [insert brand]",
            "Partnership with [insert company]"
        ]

    def optimize_for_virality(self, content: dict, platform: str = "general") -> dict:
        """
        Optimizes content for maximum viral potential and engagement.
        """
        self.logger.info(f"Optimizing content for virality on {platform}...")
        
        original_title = content.get('content', {}).get('title', content.get('topic', ''))
        original_description = content.get('content', {}).get('description', '')
        original_script = content.get('content', {}).get('script', '')
        
        # Platform-specific optimizations
        if platform.lower() == "tiktok":
            optimized = self._optimize_for_tiktok(content)
        elif platform.lower() == "instagram":
            optimized = self._optimize_for_instagram(content)
        elif platform.lower() == "twitter":
            optimized = self._optimize_for_twitter(content)
        elif platform.lower() == "youtube":
            optimized = self._optimize_for_youtube(content)
        else:
            optimized = self._optimize_general(content)
        
        # Add universal viral elements
        optimized = self._add_viral_elements(optimized, platform)
        optimized = self._add_engagement_triggers(optimized, platform)
        optimized = self._optimize_timing(optimized)
        
        self.logger.success(f"Content optimized for maximum virality on {platform}")
        return optimized

    def _optimize_for_tiktok(self, content: dict) -> dict:
        """TikTok-specific optimizations"""
        title = content.get('content', {}).get('title', '')
        
        # TikTok loves short, punchy titles with trending elements
        viral_title = f"{random.choice(self.viral_hooks)} {title}"
        
        # TikTok script should be conversational and fast-paced
        script = content.get('content', {}).get('script', '')
        tiktok_script = f"Hey TikTok! {script} {random.choice(self.engagement_triggers)}"
        
        # TikTok description with hashtags
        description = f"{viral_title}\n\n"
        description += f"#{content.get('topic', '').replace(' ', '').lower()} "
        description += "#fyp #viral #trending #ai #automation #contentcreator #business #entrepreneur"
        
        content['content']['title'] = viral_title
        content['content']['script'] = tiktok_script
        content['content']['description'] = description
        
        return content

    def _optimize_for_instagram(self, content: dict) -> dict:
        """Instagram-specific optimizations"""
        title = content.get('content', {}).get('title', '')
        
        # Instagram loves storytelling and personal connection
        viral_title = f"✨ {title} ✨"
        
        # Instagram script should be more detailed and personal
        script = content.get('content', {}).get('script', '')
        instagram_script = f"Hey Instagram family! 👋\n\n{script}\n\n{random.choice(self.engagement_triggers)}"
        
        # Instagram description with emojis and hashtags
        description = f"{viral_title}\n\n{script[:100]}...\n\n"
        description += "📈 Follow for more AI content\n"
        description += "💡 DM for collaborations\n"
        description += f"🔗 {random.choice(self.monetization_phrases)}\n\n"
        description += f"#{content.get('topic', '').replace(' ', '').lower()} #ai #automation #contentcreator #entrepreneur #business #marketing #growth #success #inspiration #motivation"
        
        content['content']['title'] = viral_title
        content['content']['script'] = instagram_script
        content['content']['description'] = description
        
        return content

    def _optimize_for_twitter(self, content: dict) -> dict:
        """Twitter-specific optimizations"""
        title = content.get('content', {}).get('title', '')
        
        # Twitter loves concise, impactful statements with threads
        viral_title = f"🧵 THREAD: {title}"
        
        # Twitter script should be broken into tweet-sized chunks
        script = content.get('content', {}).get('script', '')
        twitter_script = f"{viral_title}\n\n1/{self._count_tweets(script)}\n\n{script[:250]}..."
        
        # Twitter description (this would be the first tweet)
        description = f"{viral_title}\n\n{script[:200]}...\n\n{random.choice(self.engagement_triggers)}"
        
        content['content']['title'] = viral_title
        content['content']['script'] = twitter_script
        content['content']['description'] = description
        
        return content

    def _optimize_for_youtube(self, content: dict) -> dict:
        """YouTube-specific optimizations"""
        title = content.get('content', {}).get('title', '')
        
        # YouTube loves clickbait titles with numbers and emotional triggers
        viral_title = f"{random.choice(self.viral_hooks)} {title} (2025 UPDATE)"
        
        # YouTube script should have strong intro and outro
        script = content.get('content', {}).get('script', '')
        youtube_script = f"What's up YouTube! In today's video, {script}\n\nDon't forget to SMASH that subscribe button and ring the notification bell! {random.choice(self.engagement_triggers)}"
        
        # YouTube description with timestamps and links
        description = f"{viral_title}\n\n"
        description += f"In this video: {script[:150]}...\n\n"
        description += "🎯 TIMESTAMPS:\n00:00 Introduction\n01:30 Main Content\n08:45 Conclusion\n\n"
        description += f"🔗 {random.choice(self.monetization_phrases)}\n\n"
        description += f"#{content.get('topic', '').replace(' ', '').lower()} #AI #Automation #ContentCreator #YouTube #Tutorial #2025"
        
        content['content']['title'] = viral_title
        content['content']['script'] = youtube_script
        content['content']['description'] = description
        
        return content

    def _optimize_general(self, content: dict) -> dict:
        """General platform optimizations"""
        title = content.get('content', {}).get('title', '')
        viral_title = f"{random.choice(self.viral_hooks)} {title}"
        
        script = content.get('content', {}).get('script', '')
        optimized_script = f"{script} {random.choice(self.engagement_triggers)}"
        
        content['content']['title'] = viral_title
        content['content']['script'] = optimized_script
        
        return content

    def _add_viral_elements(self, content: dict, platform: str) -> dict:
        """Add universal viral elements"""
        # Add urgency and scarcity
        urgency_phrases = [
            "Limited time only!",
            "Don't miss out!",
            "Act fast!",
            "Only available today!",
            "Exclusive offer!"
        ]
        
        # Add social proof
        social_proof = [
            "Thousands are already doing this!",
            "Join 10K+ successful creators!",
            "Proven by experts!",
            "Celebrity-endorsed method!",
            "Viral technique!"
        ]
        
        description = content.get('content', {}).get('description', '')
        if random.choice([True, False]):  # 50% chance to add viral elements
            description += f"\n\n⚡ {random.choice(urgency_phrases)}"
            description += f"\n👥 {random.choice(social_proof)}"
        
        content['content']['description'] = description
        return content

    def _add_engagement_triggers(self, content: dict, platform: str) -> dict:
        """Add engagement-boosting elements"""
        description = content.get('content', {}).get('description', '')
        
        # Add call-to-action based on platform
        if platform.lower() in ['instagram', 'tiktok']:
            description += f"\n\n💬 {random.choice(self.engagement_triggers)}"
        elif platform.lower() == 'twitter':
            description += f"\n\n🔄 RT if you found this valuable!"
        elif platform.lower() == 'youtube':
            description += f"\n\n👍 LIKE and SUBSCRIBE for more content like this!"
        
        content['content']['description'] = description
        return content

    def _optimize_timing(self, content: dict) -> dict:
        """Add timing-based optimizations"""
        current_hour = datetime.now().hour
        
        # Add time-relevant hooks
        if 6 <= current_hour <= 10:
            time_hook = "Perfect for your morning routine!"
        elif 11 <= current_hour <= 14:
            time_hook = "Lunch break learning!"
        elif 15 <= current_hour <= 18:
            time_hook = "Afternoon productivity boost!"
        elif 19 <= current_hour <= 23:
            time_hook = "Evening inspiration!"
        else:
            time_hook = "Late night scroll-worthy content!"
        
        description = content.get('content', {}).get('description', '')
        description += f"\n\n⏰ {time_hook}"
        
        content['content']['description'] = description
        return content

    def _count_tweets(self, text: str) -> int:
        """Count how many tweets a text would need"""
        return max(1, len(text) // 280 + 1)

    def generate_hashtags(self, topic: str, platform: str = "general") -> list:
        """Generate optimized hashtags for the topic and platform"""
        base_hashtags = ["AI", "Automation", "ContentCreator", "Viral", "Trending"]
        
        # Topic-specific hashtags
        topic_words = topic.lower().replace("&", "and").split()
        topic_hashtags = [word.capitalize() for word in topic_words if len(word) > 3]
        
        # Platform-specific hashtags
        platform_hashtags = {
            "tiktok": ["fyp", "foryou", "viral", "trending", "tiktoktrend"],
            "instagram": ["instagood", "photooftheday", "follow", "explore", "reels"],
            "twitter": ["thread", "twitterthread", "viral", "trending", "breakingthread"],
            "youtube": ["youtubeshorts", "subscribe", "tutorial", "howto", "2025"]
        }
        
        all_hashtags = base_hashtags + topic_hashtags + platform_hashtags.get(platform.lower(), [])
        return list(set(all_hashtags))  # Remove duplicates
