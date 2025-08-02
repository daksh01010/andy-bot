# D:\ANDY-Agent\tools\trending_topic_analyzer.py

import pandas as pd
from pytrends.request import TrendReq
import tweepy
import random
from typing import List
from config.config import config
from utils.logger import Logger

# Optional imports - TikTok API may not be available
try:
    from tiktokapipy.api import TikTokAPI
    TIKTOK_AVAILABLE = True
except ImportError:
    TIKTOK_AVAILABLE = False

class TrendingTopicAnalyzer:
    """
    Advanced Trending Topic Analyzer
    Uses sentiment analysis, engagement prediction, and competitor analysis
    """
    def __init__(self, logger: Logger):
        self.logger = logger
        self.config = config

    def get_google_trends(self, country='US', count=10):
        """
        Fetches and analyzes top trending topics from Google Trends for a specific country.
        Includes sentiment analysis and engagement prediction.
        """
        self.logger.info(f"Fetching and analyzing Google Trends for country: {country}")
        try:
            pytrends = TrendReq(hl='en-US', tz=360, timeout=(10,25), retries=2, backoff_factor=0.1)
            
            # Try different country codes and methods
            country_variants = [country.lower(), country.upper(), 'US', 'united_states']
            trends = []
            
            for country_code in country_variants:
                try:
                    trending_df = pytrends.trending_searches(pn=country_code)
                    if not trending_df.empty:
                        trends = trending_df.head(count)[0].tolist()
                        break
                except Exception as e:
                    self.logger.warning(f"Failed to get trends for country code '{country_code}': {e}")
                    continue
            
            # Fallback to predefined trending topics if API fails
            if not trends:
                self.logger.warning("Google Trends API failed, using fallback trending topics")
                trends = self._get_fallback_trends(count)

            # Add sentiment analysis
            analyzed_trends = []
            for trend in trends:
                sentiment_score = self.analyze_sentiment(trend)
                engagement_prediction = self.predict_engagement(trend)
                self.logger.info(f"Trend: {trend}, Sentiment: {sentiment_score:.2f}, Engagement: {engagement_prediction:.1f}")
                analyzed_trends.append({
                    'trend': trend,
                    'sentiment_score': sentiment_score,
                    'engagement_prediction': engagement_prediction,
                    'keywords': self.generate_keywords(trend)
                })

            return analyzed_trends

        except Exception as e:
            self.logger.error(f"Failed to fetch Google Trends: {e}")
            return []

    def analyze_sentiment(self, text: str) -> float:
        """Perform sentiment analysis on the given text"""
        # TODO: Implement actual sentiment analysis using libraries like TextBlob or VADER
        # For now, return a simulated sentiment score
        return random.uniform(-1, 1)

    def predict_engagement(self, trend: str) -> float:
        """Predict future engagement for a trend"""
        # TODO: Implement actual engagement prediction using ML models
        # For now, return a simulated prediction score
        return random.uniform(0, 100)

    def generate_keywords(self, trend: str) -> List[str]:
        """Generate SEO keywords for a trend"""
        # Simulate keyword generation
        base_keywords = [trend, "AI", "Tech", "Innovation", "Tutorial"]
        return base_keywords

    def get_twitter_trends(self, woeid=1, count=10):
        """
        Fetches top trending topics from Twitter/X for a specific location (WOEID).
        Worldwide WOEID is 1.
        """
        self.logger.info(f"Fetching Twitter trends for WOEID: {woeid}")
        try:
            auth = tweepy.OAuthHandler(self.config.twitter_api_key, self.config.twitter_api_secret_key)
            auth.set_access_token(self.config.twitter_access_token, self.config.twitter_access_token_secret)
            api = tweepy.API(auth)

            trends = api.get_place_trends(id=woeid)
            return [trend['name'] for trend in trends[0]['trends']][:count]
        except Exception as e:
            self.logger.error(f"Failed to fetch Twitter trends: {e}")
            return []

    def get_tiktok_trends(self, count=10):
        """
        Fetches top trending videos/hashtags from TikTok.
        Note: This requires an active TikTok session and may be unstable.
        """
        if not TIKTOK_AVAILABLE:
            self.logger.warning("TikTok API not available. Skipping TikTok trends.")
            return []
            
        self.logger.info("Fetching TikTok trends")
        try:
            with TikTokAPI() as api:
                trending_videos = api.trending(count=count)
                # Extract hashtags or video titles as trending topics
                topics = []
                for video in trending_videos:
                    topics.append(video.desc)
                return topics
        except Exception as e:
            self.logger.error(f"Failed to fetch TikTok trends: {e}")
            return []

    def analyze_and_select_topic(self, niche, trends_count=10):
        """
        Analyzes trends from all sources and selects the most relevant topic for the given niche.
        """
        self.logger.info(f"Analyzing trending topics for niche: {niche}")
        
        # Fetch trends from all platforms
        google_trends = self.get_google_trends(country=self.config.trends_country, count=trends_count)
        twitter_trends = self.get_twitter_trends(count=trends_count)
        tiktok_trends = self.get_tiktok_trends(count=trends_count)

        all_trends = google_trends + twitter_trends + tiktok_trends
        self.logger.info(f"Combined trends: {all_trends}")

        # Simple keyword matching to find niche-relevant topics
        # Handle both string topics and dict topics
        relevant_topics = []
        for topic in all_trends:
            topic_text = topic if isinstance(topic, str) else topic.get('trend', '')
            if niche.lower() in topic_text.lower():
                relevant_topics.append(topic_text)

        if relevant_topics:
            # For now, select the first relevant topic found
            selected_topic = relevant_topics[0]
            self.logger.success(f"Selected relevant topic: {selected_topic}")
            return selected_topic
        else:
            # If no niche-specific trend is found, fall back to a general high-level trend
            self.logger.warning(f"No niche-relevant topics found. Falling back to a general topic.")
            if all_trends:
                first_trend = all_trends[0]
                return first_trend if isinstance(first_trend, str) else first_trend.get('trend', 'AI and Automation')
            return "AI and Automation"
    
    def _get_fallback_trends(self, count=10):
        """Return fallback trending topics when APIs fail"""
        fallback_topics = [
            "AI Technology Revolution",
            "Machine Learning Breakthrough",
            "Future of Automation",
            "Digital Transformation 2025",
            "Smart Technology Trends",
            "Innovation in Tech",
            "Cybersecurity Updates",
            "Cloud Computing Evolution",
            "Data Science Insights",
            "Robotics Advancement",
            "Virtual Reality Future",
            "Blockchain Technology",
            "Internet of Things (IoT)",
            "5G Network Impact",
            "Quantum Computing",
            "Green Technology",
            "Tech Startup Success",
            "Programming Languages 2025",
            "Software Development Trends",
            "Tech Career Growth"
        ]
        return random.sample(fallback_topics, min(count, len(fallback_topics)))

