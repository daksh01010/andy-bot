from typing import Dict, Any
from config.config import config
from utils.logger import Logger
from utils.simple_ai_provider import SimpleAIProvider

class ContentWriter:
    def __init__(self, logger: Logger):
        self.logger = logger
        self.config = config
        self.ai_provider = SimpleAIProvider(logger)
        
    def create_content(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Generate video script content based on the planned task."""
        self.logger.info(f"Creating video content for topic: {task['topic']}")
        
        content = {}
        if task['type'] == 'short_video':
            content = self._create_viral_video_script(task['topic'])
        else:
            self.logger.warning(f"Unsupported content type: {task['type']}")
            return {'error': 'Unsupported content type'}
            
        return {**task, 'content': content}

    def _create_viral_video_script(self, topic: str) -> Dict[str, Any]:
        """Generate a script for a viral YouTube Short."""
        self.logger.info(f"Generating viral video script for: {topic}")
        
        prompt = f"""
        You are an expert scriptwriter for viral YouTube Shorts.
        Your task is to create a complete script and production plan for a video about: "{topic}".
        The video must be highly engaging, fast-paced, and under 60 seconds.

        Please generate the following in a JSON format:
        1.  "seo_title": A catchy, SEO-optimized title (under 70 characters).
        2.  "seo_description": A detailed, keyword-rich description (2-3 paragraphs) that includes relevant hashtags.
        3.  "video_script": The full voiceover script. It must start with a powerful hook (first 3 seconds) and have a clear call-to-action at the end.
        4.  "visual_plan": A list of suggested visual elements, b-roll, or on-screen text overlays that sync with the script.
        5.  "hashtags": A list of 10-15 relevant hashtags for YouTube.

        Example JSON structure:
        {{
            "seo_title": "This AI Tool Will Change Everything!",
            "seo_description": "Discover the revolutionary AI that's automating content creation... #AI #FutureTech #Automation",
            "video_script": "(Hook) You won't believe what this new AI can do! (Main) It can write code, create art... (CTA) Subscribe for more!",
            "visual_plan": ["Fast-paced clips of AI interfaces", "Text overlay: 'Mind-Blowing AI'", "Demonstration of the tool in action"],
            "hashtags": ["#AI", "#Tech", "#Innovation", "#YouTubeShorts"]
        }}
        """
        
        # Try to generate content using AI provider
        try:
            return self.ai_provider.generate_content(prompt, is_json=True)
        except Exception as e:
            self.logger.error(f"AI content generation failed: {e}")
            self.logger.info("Using template-based fallback content generation")
            return self._create_fallback_content(topic)
    
    def _create_fallback_content(self, topic: str) -> Dict[str, Any]:
        """Create fallback content when AI generation fails"""
        import random
        
        # Generate basic content structure
        hook_options = [
            f"You won't believe what's happening with {topic}!",
            f"This {topic} breakthrough will shock you!",
            f"Everything you know about {topic} is about to change!",
            f"The future of {topic} is here and it's incredible!",
            f"This {topic} secret will blow your mind!"
        ]
        
        cta_options = [
            "Subscribe for more amazing tech updates!",
            "Like if this surprised you! Follow for more!",
            "Comment what you think below! Don't forget to subscribe!",
            "Share this with someone who needs to see it!",
            "Hit that notification bell for the latest updates!"
        ]
        
        hook = random.choice(hook_options)
        cta = random.choice(cta_options)
        
        # Create structured content
        fallback_content = {
            "seo_title": f"{topic}: The Future is Here!",
            "seo_description": f"""Discover the incredible world of {topic} and how it's revolutionizing everything we know. From cutting-edge innovations to real-world applications, this video explores the amazing possibilities ahead.

Join us as we dive deep into {topic} and uncover the technologies that are shaping our future. Whether you're a tech enthusiast or just curious about what's next, this video has something for everyone.

#Technology #Innovation #Future #AI #Tech #Trending #Viral #Educational #Science #TechNews #Breakthrough #Digital #Modern #Advanced #Revolutionary""",
            "video_script": f"{hook} In today's video, we're exploring the fascinating world of {topic}. From groundbreaking innovations to real-world applications, {topic} is transforming the way we live and work. The latest developments show incredible potential for the future. What makes this so exciting is how accessible these technologies are becoming. {cta}",
            "visual_plan": [
                f"Dynamic opening with {topic} visuals",
                "Text overlay with key statistics",
                "Fast-paced montage of technology in action",
                "Compelling before/after comparisons",
                "Futuristic graphics and animations",
                "Strong call-to-action screen"
            ],
            "hashtags": [
                "#" + topic.replace(" ", ""),
                "#Technology",
                "#Innovation",
                "#AI",
                "#Future",
                "#TechNews",
                "#Breakthrough",
                "#Digital",
                "#Science",
                "#Trending",
                "#Viral",
                "#Educational",
                "#Modern",
                "#Advanced",
                "#Revolutionary"
            ]
        }
        
        return fallback_content

