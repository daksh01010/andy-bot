# D:\ANDY-Agent\agents\multi_platform_poster.py

import os
import requests
import tweepy
import time
from typing import Dict, Any, List
from utils.logger import Logger
from config.config import config
from utils.google_auth import GoogleAuth, YOUTUBE_SCOPES, BLOGGER_SCOPES
from googleapiclient.http import MediaFileUpload
import json

class MultiPlatformPoster:
    """
    🌐 MULTI-PLATFORM CONTENT DISTRIBUTOR 🌐
    
    Supports:
    - YouTube (Shorts + Long-form)
    - Instagram (Posts + Reels + Stories)
    - TikTok (Videos)
    - Twitter/X (Videos + Threads)
    - Blogger (SEO Blog Posts)
    - Facebook (Pages + Groups)
    """
    
    def __init__(self, logger: Logger):
        self.logger = logger
        self.config = config
        self.platforms_config = config.get_platform_configs()
        
    def post_to_all_platforms(self, content_task: Dict[str, Any], video_path: str) -> Dict[str, Any]:
        """Post content to all enabled platforms simultaneously"""
        self.logger.info("🚀 Starting multi-platform distribution...")
        
        results = {}
        content_details = content_task.get('content', {})
        
        # Platform posting order (most important first)
        platform_methods = [
            ('youtube', self._post_to_youtube),
            ('instagram', self._post_to_instagram),
            ('tiktok', self._post_to_tiktok),
            ('twitter', self._post_to_twitter),
            ('blogger', self._post_to_blogger),
            ('facebook', self._post_to_facebook)
        ]
        
        successful_posts = 0
        total_platforms = len([p for p, _ in platform_methods if self.platforms_config.get(p, {}).get('enabled', False)])
        
        for platform_name, post_method in platform_methods:
            if not self.platforms_config.get(platform_name, {}).get('enabled', False):
                self.logger.info(f"⏭️ Skipping {platform_name} (not configured)")
                continue
                
            self.logger.info(f"📤 Posting to {platform_name.upper()}...")
            
            try:
                result = post_method(content_task, video_path)
                results[platform_name] = result
                
                if result.get('status') == 'Success':
                    successful_posts += 1
                    self.logger.success(f"✅ {platform_name.upper()}: {result.get('link', 'Posted successfully')}")
                else:
                    self.logger.error(f"❌ {platform_name.upper()}: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                self.logger.error(f"💥 {platform_name.upper()} failed: {e}")
                results[platform_name] = {'status': 'Failed', 'error': str(e)}
            
            # Rate limiting between platforms
            time.sleep(2)
        
        self.logger.success(f"🎉 Multi-platform posting complete! {successful_posts}/{total_platforms} successful")
        return {
            'total_platforms': total_platforms,
            'successful_posts': successful_posts,
            'results': results,
            'overall_status': 'Success' if successful_posts > 0 else 'Failed'
        }
    
    def _post_to_youtube(self, task: Dict[str, Any], video_path: str) -> Dict[str, Any]:
        """Enhanced YouTube posting with Shorts optimization"""
        try:
            # Get YouTube service
            credentials_path = self.config.google_credentials_path
            auth = GoogleAuth(credentials_path, "token_youtube.json", YOUTUBE_SCOPES)
            youtube_service = auth.build_service('youtube', 'v3')
            
            content_details = task.get('content', {})
            title = content_details.get('seo_title', task['topic'])
            description = self._enhance_youtube_description(content_details)
            tags = content_details.get('hashtags', ['#AI', '#Shorts'])
            
            # Enhanced video metadata
            video_body = {
                'snippet': {
                    'title': title[:100],
                    'description': description[:5000],
                    'tags': tags,
                    'categoryId': self.config.youtube_category_id or '28',
                    'defaultLanguage': self.config.video_language,
                    'defaultAudioLanguage': self.config.video_language
                },
                'status': {
                    'privacyStatus': 'public',
                    'selfDeclaredMadeForKids': False,
                    'embeddable': True,
                    'publicStatsViewable': True
                }
            }
            
            media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype='video/mp4')
            
            insert_request = youtube_service.videos().insert(
                part=",".join(video_body.keys()),
                body=video_body,
                media_body=media
            )
            
            response = insert_request.execute()
            video_id = response['id']
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            
            return {'status': 'Success', 'link': video_url, 'video_id': video_id}
            
        except Exception as e:
            return {'status': 'Failed', 'error': str(e)}
    
    def _post_to_instagram(self, task: Dict[str, Any], video_path: str) -> Dict[str, Any]:
        """Post to Instagram as Reel"""
        try:
            if not self.config.instagram_access_token:
                return {'status': 'Failed', 'error': 'Instagram access token not configured'}
            
            content_details = task.get('content', {})
            caption = self._create_instagram_caption(content_details)
            
            # Upload video to Instagram
            url = f"https://graph.facebook.com/v18.0/{self.config.instagram_business_account_id}/media"
            
            # First, create the media object
            params = {
                'media_type': 'VIDEO',
                'video_url': video_path,  # This would need to be a public URL
                'caption': caption,
                'access_token': self.config.instagram_access_token
            }
            
            response = requests.post(url, params=params)
            if response.status_code == 200:
                media_id = response.json()['id']
                
                # Publish the media
                publish_url = f"https://graph.facebook.com/v18.0/{self.config.instagram_business_account_id}/media_publish"
                publish_params = {
                    'creation_id': media_id,
                    'access_token': self.config.instagram_access_token
                }
                
                publish_response = requests.post(publish_url, params=publish_params)
                if publish_response.status_code == 200:
                    post_id = publish_response.json()['id']
                    return {'status': 'Success', 'link': f"https://instagram.com/p/{post_id}", 'post_id': post_id}
            
            return {'status': 'Failed', 'error': f'Instagram API error: {response.text}'}
            
        except Exception as e:
            return {'status': 'Failed', 'error': str(e)}
    
    def _post_to_tiktok(self, task: Dict[str, Any], video_path: str) -> Dict[str, Any]:
        """Post to TikTok (Note: TikTok API has limited access)"""
        try:
            if not self.config.tiktok_access_token:
                return {'status': 'Failed', 'error': 'TikTok access token not configured'}
            
            # TikTok posting would require special API access
            # For now, return a placeholder
            return {'status': 'Pending', 'message': 'TikTok posting requires special API approval'}
            
        except Exception as e:
            return {'status': 'Failed', 'error': str(e)}
    
    def _post_to_twitter(self, task: Dict[str, Any], video_path: str) -> Dict[str, Any]:
        """Post video to Twitter/X"""
        try:
            # Initialize Twitter API
            auth = tweepy.OAuthHandler(
                self.config.twitter_api_key,
                self.config.twitter_api_secret_key
            )
            auth.set_access_token(
                self.config.twitter_access_token,
                self.config.twitter_access_token_secret
            )
            
            api = tweepy.API(auth)
            client = tweepy.Client(
                consumer_key=self.config.twitter_api_key,
                consumer_secret=self.config.twitter_api_secret_key,
                access_token=self.config.twitter_access_token,
                access_token_secret=self.config.twitter_access_token_secret
            )
            
            content_details = task.get('content', {})
            tweet_text = self._create_twitter_thread(content_details)
            
            # Upload video
            media = api.media_upload(video_path)
            
            # Post tweet with video
            tweet = client.create_tweet(text=tweet_text[:280], media_ids=[media.media_id])
            tweet_url = f"https://twitter.com/user/status/{tweet.data['id']}"
            
            return {'status': 'Success', 'link': tweet_url, 'tweet_id': tweet.data['id']}
            
        except Exception as e:
            return {'status': 'Failed', 'error': str(e)}
    
    def _post_to_blogger(self, task: Dict[str, Any], video_path: str) -> Dict[str, Any]:
        """Create SEO blog post on Blogger"""
        try:
            credentials_path = self.config.google_credentials_path
            auth = GoogleAuth(credentials_path, "token_blogger.json", BLOGGER_SCOPES)
            blogger_service = auth.build_service('blogger', 'v3')
            
            content_details = task.get('content', {})
            blog_post = self._create_seo_blog_post(content_details, task['topic'])
            
            post_body = {
                'title': blog_post['title'],
                'content': blog_post['body_html']
            }
            
            posts = blogger_service.posts()
            request = posts.insert(blogId=self.config.blogger_blog_id, body=post_body)
            response = request.execute()
            
            post_url = response['url']
            return {'status': 'Success', 'link': post_url, 'post_id': response['id']}
            
        except Exception as e:
            return {'status': 'Failed', 'error': str(e)}
    
    def _post_to_facebook(self, task: Dict[str, Any], video_path: str) -> Dict[str, Any]:
        """Post to Facebook Page"""
        try:
            # Facebook posting implementation
            return {'status': 'Pending', 'message': 'Facebook posting not yet implemented'}
            
        except Exception as e:
            return {'status': 'Failed', 'error': str(e)}
    
    def _enhance_youtube_description(self, content_details: Dict[str, Any]) -> str:
        """Create optimized YouTube description with chapters, links, and CTAs"""
        base_description = content_details.get('seo_description', '')
        
        enhanced_description = f"""{base_description}

🎯 CHAPTERS:
00:00 Introduction
00:05 Key Points
00:45 Call to Action

📚 RESOURCES:
🔗 Free AI Tools: https://your-website.com/ai-tools
🔗 Join Discord Community: https://discord.gg/your-server
🔗 Newsletter: https://your-website.com/newsletter

🏷️ TAGS:
{' '.join(content_details.get('hashtags', ['#AI', '#Technology']))}

👋 CONNECT WITH US:
• Instagram: @your_handle
• Twitter: @your_handle
• Website: https://your-website.com

💡 SUPPORT THE CHANNEL:
If this helped you, please LIKE, SHARE, and SUBSCRIBE!

#AI #Technology #YouTubeShorts #Innovation #Automation
"""
        return enhanced_description
    
    def _create_instagram_caption(self, content_details: Dict[str, Any]) -> str:
        """Create Instagram-optimized caption"""
        title = content_details.get('seo_title', 'Amazing AI Content!')
        hashtags = content_details.get('hashtags', [])
        
        caption = f"""🔥 {title}

{content_details.get('seo_description', '')}

Double tap if you found this helpful! 💕

Follow @your_handle for more AI tips 🚀

{' '.join(hashtags)}
#reels #viral #ai #technology #innovation #trending"""
        
        return caption[:2200]  # Instagram caption limit
    
    def _create_twitter_thread(self, content_details: Dict[str, Any]) -> str:
        """Create Twitter-optimized thread starter"""
        title = content_details.get('seo_title', 'AI Innovation!')
        
        tweet = f"""🧵 THREAD: {title}

{content_details.get('seo_description', '')[:200]}...

Watch the full video below 👇

{' '.join(content_details.get('hashtags', ['#AI', '#Tech'])[:3])}"""
        
        return tweet[:280]  # Twitter character limit
    
    def _create_seo_blog_post(self, content_details: Dict[str, Any], topic: str) -> Dict[str, Any]:
        """Create comprehensive SEO blog post"""
        title = f"{content_details.get('seo_title', topic)} - Complete Guide 2025"
        
        body_html = f"""
        <div class="blog-post">
            <h1>{title}</h1>
            
            <div class="video-embed">
                <p><strong>🎥 Watch the video version:</strong></p>
                <!-- Video will be embedded after YouTube upload -->
            </div>
            
            <h2>Introduction</h2>
            <p>{content_details.get('seo_description', f'Everything you need to know about {topic}.')}</p>
            
            <h2>Key Takeaways</h2>
            <ul>
                <li>Understanding {topic} fundamentals</li>
                <li>Practical applications and benefits</li>
                <li>Future trends and opportunities</li>
                <li>Getting started with {topic}</li>
            </ul>
            
            <h2>In-Depth Analysis</h2>
            <p>In today's rapidly evolving digital landscape, {topic} has become increasingly important for businesses and individuals alike. This comprehensive guide will walk you through everything you need to know to get started and succeed.</p>
            
            <h3>Benefits of {topic}</h3>
            <p>The advantages of implementing {topic} include:</p>
            <ul>
                <li>Increased efficiency and productivity</li>
                <li>Cost reduction and resource optimization</li>
                <li>Competitive advantage in the market</li>
                <li>Future-proofing your skills and business</li>
            </ul>
            
            <h3>Getting Started</h3>
            <p>To begin your journey with {topic}, follow these essential steps:</p>
            <ol>
                <li>Research and understand the basics</li>
                <li>Identify your specific needs and goals</li>
                <li>Start with small, manageable implementations</li>
                <li>Scale gradually based on results and learning</li>
            </ol>
            
            <h2>Conclusion</h2>
            <p>As we continue to advance in the digital age, {topic} will play an increasingly important role in shaping our future. By staying informed and embracing these changes, you can position yourself for success in this exciting field.</p>
            
            <div class="cta-section">
                <h3>Take Action Today</h3>
                <p>Ready to dive deeper into {topic}? Subscribe to our newsletter for the latest insights and practical tips!</p>
                <p><strong>Keywords:</strong> {', '.join(content_details.get('hashtags', [topic]))}</p>
            </div>
        </div>
        """
        
        return {
            'title': title,
            'body_html': body_html,
            'meta_description': f"Complete guide to {topic} - benefits, implementation, and future trends. Learn everything you need to know to get started today.",
            'keywords': [topic.lower(), 'guide', 'tutorial', '2025', 'technology', 'ai']
        }
