"""Simple AI Provider that works with existing keys"""

from typing import Dict, Any
from config.config import config
from utils.logger import Logger
import requests
import json

class SimpleAIProvider:
    def __init__(self, logger: Logger):
        self.logger = logger
        self.config = config

    def generate_content(self, prompt: str, is_json: bool = False) -> Dict[str, Any]:
        """Generate content using multiple providers"""
        
        # Try OpenAI GPT-4 first
        if self.config.openai_api_key:
            try:
                result = self._generate_with_openai(prompt)
                if 'error' not in result:
                    return result
            except Exception as e:
                self.logger.warning(f"OpenAI failed: {e}")
        
        # Then try Claude by Anthropic
        if self.config.anthropic_api_key:
            try:
                result = self._generate_with_anthropic(prompt)
                if 'error' not in result:
                    return result
            except Exception as e:
                self.logger.warning(f"Anthropic failed: {e}")
        
        # Try Hugging Face Transformers
        if self.config.huggingface_api_key:
            try:
                result = self._generate_with_huggingface(prompt)
                if 'error' not in result:
                    return result
            except Exception as e:
                self.logger.warning(f"HuggingFace failed: {e}")

        # Try Stability AI for image generation
        if self.config.stability_api_key:
            try:
                result = self._generate_images_with_stability(prompt)
                if 'error' not in result:
                    return result
            except Exception as e:
                self.logger.warning(f"Stability AI failed: {e}")

        # If all fail, use template-based response
        self.logger.info("Using template-based fallback content generation")
        return self._generate_template_content(prompt, is_json)

    def _generate_with_anthropic(self, prompt: str) -> Dict[str, Any]:
        """Try Anthropic API"""
        headers = {
            'Authorization': f'Bearer {self.config.anthropic_api_key}',
            'Content-Type': 'application/json'
        }
        data = {
            'prompt': prompt,
            'max_tokens_to_sample': 300,
            'stop_sequences': ['\n']
        }
        
        try:
            response = requests.post('https://api.anthropic.com/v1/completions', headers=headers, json=data, timeout=30)
            response.raise_for_status()
            result = response.json()
            content = result['completion']
            return self._parse_response(content)
        except Exception as e:
            return {'error': f'Anthropic API call failed: {e}'}

    def _generate_with_openai(self, prompt: str) -> Dict[str, Any]:
        """Try OpenAI API"""
        headers = {
            'Authorization': f'Bearer {self.config.openai_api_key}',
            'Content-Type': 'application/json'
        }
        
        data = {
            'model': 'gpt-4',
            'messages': [{'role': 'user', 'content': prompt}],
            'max_tokens': 1500,
            'temperature': 0.7
        }
        
        try:
            response = requests.post(
                'https://api.openai.com/v1/chat/completions',
                headers=headers,
                json=data,
                timeout=30
            )
            response.raise_for_status()
            result = response.json()
            content = result['choices'][0]['message']['content']
            return self._parse_response(content)
        except Exception as e:
            return {'error': f'OpenAI API call failed: {e}'}

    def _generate_with_huggingface(self, prompt: str) -> Dict[str, Any]:
        """Try Hugging Face API"""
        headers = {
            'Authorization': f'Bearer {self.config.huggingface_api_key}',
            'Content-Type': 'application/json'
        }
        data = {
            'inputs': prompt,
            'parameters': {
                'max_length': 250,
                'return_full_text': False
            }
        }

        try:
            response = requests.post('https://api-inference.huggingface.co/models/gpt2', json=data, headers=headers)
            response.raise_for_status()
            result = response.json()
            content = result[0]['generated_text']
            return {'content': content}
        except Exception as e:
            return {'error': f'Hugging Face API call failed: {e}'}

    def _generate_images_with_stability(self, prompt: str) -> Dict[str, Any]:
        """Try Stability AI for image generation based on prompt"""
        headers = {
            'Authorization': f'Bearer {self.config.stability_api_key}'
        }
        data = {
            'text_prompts': [{'content': prompt}],
            'width': 512,
            'height': 512,
            'seed': 12345
        }

        try:
            response = requests.post('https://stability.ai/api/v2/generate', headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            return {'image_url': result['artifacts'][0]['url']}
        except Exception as e:
            return {'error': f'Stability AI image generation failed: {e}'}

    def _generate_template_content(self, prompt: str, is_json: bool = False) -> Dict[str, Any]:
        """Generate basic template content when APIs fail"""
        
        # Extract topic from prompt
        topic = "AI and Technology"
        if "about:" in prompt:
            topic = prompt.split("about:")[-1].split("\n")[0].strip()
        elif "for:" in prompt:
            topic = prompt.split("for:")[-1].split("\n")[0].strip()
        
        # Determine content type from prompt
        if "blog post" in prompt.lower():
            return {
                "title": f"Everything You Need to Know About {topic}",
                "body_html": f"""
                <h2>Introduction to {topic}</h2>
                <p>In today's rapidly evolving digital landscape, {topic} has become increasingly important for businesses and individuals alike.</p>
                
                <h2>Key Benefits of {topic}</h2>
                <p>Understanding {topic} can provide numerous advantages:</p>
                <ul>
                    <li>Improved efficiency and productivity</li>
                    <li>Better decision-making capabilities</li>
                    <li>Enhanced competitive advantage</li>
                    <li>Future-ready solutions</li>
                </ul>
                
                <h2>Getting Started</h2>
                <p>To begin your journey with {topic}, consider these essential steps:</p>
                <p>1. Research the fundamentals</p>
                <p>2. Identify your specific needs</p>
                <p>3. Start with small implementations</p>
                <p>4. Scale gradually based on results</p>
                
                <h2>Conclusion</h2>
                <p>As we move forward, {topic} will continue to shape our digital future. Stay informed and embrace these changes to remain competitive.</p>
                """,
                "meta_description": f"Comprehensive guide to {topic} - benefits, implementation, and future trends.",
                "keywords": [topic.lower(), "technology", "digital transformation", "innovation"]
            }
        
        elif "video script" in prompt.lower():
            # Return the format expected by the content writer
            return {
                "seo_title": f"Amazing {topic} Tips That Will Blow Your Mind!",
                "seo_description": f"Discover the secrets of {topic} in this quick tutorial! Learn how {topic} can transform your productivity and efficiency. Perfect for beginners and experts alike. #AI #Technology #Tutorial #Productivity #Innovation",
                "video_script": f"Want to master {topic} in under 60 seconds? Here's how! {topic} is revolutionizing the way we work and live. Here are 3 key things you need to know: 1. It saves time and increases productivity 2. It's more accessible than ever before 3. The future belongs to those who adapt early. The best part? You can start today with just basic knowledge! Like this video if you found it helpful, follow for more tech tips, and comment below with your {topic} questions!",
                "visual_plan": [
                    "Show animated graphics for key points",
                    "Use trending music and fast cuts", 
                    "Display key statistics as text overlay",
                    "End with subscribe button animation"
                ],
                "hashtags": ["#AI", "#Technology", "#Tutorial", "#Tips", "#Innovation", "#Productivity", "#YouTubeShorts"]
            }
        
        else:
            # Generic content
            return {
                "content": f"Here's valuable information about {topic}:\n\n{topic} is an important topic that offers many benefits and opportunities. By understanding the fundamentals and staying up-to-date with latest trends, you can leverage {topic} effectively in your personal or professional endeavors.\n\nKey takeaways:\n- Stay informed about {topic}\n- Apply practical knowledge\n- Continue learning and adapting\n- Share your experiences with others",
                "raw_response": True
            }

    def _parse_response(self, response_text: str) -> Dict[str, Any]:
        """Parse JSON from the AI response"""
        try:
            # Clean the response to ensure valid JSON
            clean_text = response_text.strip()
            # Remove potential markdown code blocks
            if clean_text.startswith("```json"):
                clean_text = clean_text[7:]
            if clean_text.endswith("```"):
                clean_text = clean_text[:-3]
            
            return json.loads(clean_text)
        except json.JSONDecodeError:
            return {'content': response_text, 'raw_response': True}
