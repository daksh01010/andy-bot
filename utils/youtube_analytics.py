# D:\ANDY-Agent\utils\youtube_analytics.py

import os
from datetime import datetime, timedelta
from googleapiclient.discovery import build
from utils.google_auth import GoogleAuth
from config.config import config
from typing import Dict, List, Any

class YouTubeAnalytics:
    def __init__(self, logger):
        self.logger = logger
        self.config = config
        self.analytics_service = None
        self.youtube_service = None
        
    def _get_services(self):
        """Initialize YouTube Analytics and YouTube Data services"""
        try:
            credentials_path = self.config.google_credentials_path
            token_path = "token_youtube_analytics.json"
            
            scopes = [
                'https://www.googleapis.com/auth/youtube.readonly',
                'https://www.googleapis.com/auth/yt-analytics.readonly'
            ]
            
            auth = GoogleAuth(credentials_path, token_path, scopes)
            credentials = auth.get_credentials()
            
            self.analytics_service = build('youtubeAnalytics', 'v2', credentials=credentials)
            self.youtube_service = build('youtube', 'v3', credentials=credentials)
            
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize YouTube services: {e}")
            return False
    
    def get_channel_statistics(self) -> Dict[str, Any]:
        """Get basic channel statistics"""
        if not self._get_services():
            return {}
            
        try:
            # Get channel details
            channel_response = self.youtube_service.channels().list(
                part='statistics,snippet',
                id=self.config.youtube_channel_id
            ).execute()
            
            if not channel_response['items']:
                return {}
                
            channel = channel_response['items'][0]
            stats = channel['statistics']
            
            return {
                'subscriber_count': int(stats.get('subscriberCount', 0)),
                'video_count': int(stats.get('videoCount', 0)),
                'view_count': int(stats.get('viewCount', 0)),
                'channel_title': channel['snippet']['title']
            }
        except Exception as e:
            self.logger.error(f"Failed to get channel statistics: {e}")
            return {}
    
    def get_video_performance(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get video performance metrics for the last N days"""
        if not self._get_services():
            return []
            
        try:
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=days)
            
            # Get analytics data
            response = self.analytics_service.reports().query(
                ids=f'channel=={self.config.youtube_channel_id}',
                startDate=start_date.strftime('%Y-%m-%d'),
                endDate=end_date.strftime('%Y-%m-%d'),
                metrics='views,likes,dislikes,comments,shares,estimatedMinutesWatched,averageViewDuration',
                dimensions='video',
                sort='-views'
            ).execute()
            
            videos = []
            for row in response.get('rows', []):
                video_id = row[0]
                
                # Get video details
                video_response = self.youtube_service.videos().list(
                    part='snippet,statistics',
                    id=video_id
                ).execute()
                
                if video_response['items']:
                    video = video_response['items'][0]
                    videos.append({
                        'video_id': video_id,
                        'title': video['snippet']['title'],
                        'published_at': video['snippet']['publishedAt'],
                        'views': int(row[1]),
                        'likes': int(row[2]),
                        'dislikes': int(row[3]),
                        'comments': int(row[4]),
                        'shares': int(row[5]),
                        'watch_time_minutes': int(row[6]),
                        'average_view_duration': float(row[7]),
                        'thumbnail': video['snippet']['thumbnails']['medium']['url']
                    })
            
            return videos
        except Exception as e:
            self.logger.error(f"Failed to get video performance: {e}")
            return []
    
    def get_audience_insights(self, days: int = 30) -> Dict[str, Any]:
        """Get audience demographics and geographic data"""
        if not self._get_services():
            return {}
            
        try:
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=days)
            
            # Age and gender demographics
            demographics_response = self.analytics_service.reports().query(
                ids=f'channel=={self.config.youtube_channel_id}',
                startDate=start_date.strftime('%Y-%m-%d'),
                endDate=end_date.strftime('%Y-%m-%d'),
                metrics='viewerPercentage',
                dimensions='ageGroup,gender'
            ).execute()
            
            # Geographic data
            geography_response = self.analytics_service.reports().query(
                ids=f'channel=={self.config.youtube_channel_id}',
                startDate=start_date.strftime('%Y-%m-%d'),
                endDate=end_date.strftime('%Y-%m-%d'),
                metrics='views',
                dimensions='country',
                sort='-views',
                maxResults=10
            ).execute()
            
            return {
                'demographics': demographics_response.get('rows', []),
                'top_countries': geography_response.get('rows', [])
            }
        except Exception as e:
            self.logger.error(f"Failed to get audience insights: {e}")
            return {}
    
    def get_growth_metrics(self, days: int = 30) -> Dict[str, Any]:
        """Get channel growth metrics over time"""
        if not self._get_services():
            return {}
            
        try:
            end_date = datetime.now().date()
            start_date = end_date - timedelta(days=days)
            
            # Daily metrics
            response = self.analytics_service.reports().query(
                ids=f'channel=={self.config.youtube_channel_id}',
                startDate=start_date.strftime('%Y-%m-%d'),
                endDate=end_date.strftime('%Y-%m-%d'),
                metrics='views,subscribersGained,subscribersLost,estimatedMinutesWatched',
                dimensions='day'
            ).execute()
            
            daily_data = []
            for row in response.get('rows', []):
                daily_data.append({
                    'date': row[0],
                    'views': int(row[1]),
                    'subscribers_gained': int(row[2]),
                    'subscribers_lost': int(row[3]),
                    'watch_time_minutes': int(row[4])
                })
            
            return {'daily_metrics': daily_data}
        except Exception as e:
            self.logger.error(f"Failed to get growth metrics: {e}")
            return {}
