"""AI Provider Handler for multiple text generation APIs"""

from typing import Dict, Any, Optional
from config.config import config
from utils.logger import Logger
import google.generativeai as genai
import anthropic
import requests
import json

# Available providers
AVAILABLE_PROVIDERS = ["gemini", "grok", "anthropic", "huggingface", "ollama"]

class AIProvider:
    def __init__(self, logger: Logger):
        self.logger = logger
        self.config = config
        self.current_provider_index = 0
        
        # Initialize clients
        self._initialize_clients()

    def _initialize_clients(self):
        # Gemini
        if self.config.api_keys.gemini_api_key:
            genai.configure(api_key=self.config.api_keys.gemini_api_key)
            self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.gemini_model = None

        # Anthropic (Claude)
        if self.config.api_keys.anthropic_api_key:
            self.anthropic_client = anthropic.Anthropic(api_key=self.config.api_keys.anthropic_api_key)
        else:
            self.anthropic_client = None

        # Grok (via xAI)
        self.grok_api_key = self.config.api_keys.grok_api_key
        
        # Hugging Face
        self.huggingface_api_key = self.config.api_keys.huggingface_api_key
        self.huggingface_model = self.config.huggingface_model

    def generate_content(self, prompt: str, provider: Optional[str] = None) -> Dict[str, Any]:
        """Generate content using the best available provider or a specific one"""
        if provider:
            if provider in AVAILABLE_PROVIDERS:
                return self._generate_with_provider(prompt, provider)
            else:
                self.logger.error(f"Provider '{provider}' is not supported.")
                return {'error': f"Provider '{provider}' is not supported."}

        # Try providers in order of preference
        for i in range(len(AVAILABLE_PROVIDERS)):
            current_provider = AVAILABLE_PROVIDERS[self.current_provider_index]
            self.logger.info(f"Attempting to generate content with: {current_provider}")
            
            try:
                result = self._generate_with_provider(prompt, current_provider)
                if 'error' not in result:
                    self.logger.success(f"Content generated successfully with {current_provider}")
                    return result
                else:
                    self.logger.warning(f"Failed to generate with {current_provider}: {result.get('error')}")
                    self._switch_to_next_provider()

            except Exception as e:
                self.logger.error(f"Error with {current_provider}: {e}")
                self._switch_to_next_provider()
        
        self.logger.error("All AI providers failed. Please check your API keys and configuration.")
        return {'error': 'All AI providers failed'}

    def _generate_with_provider(self, prompt: str, provider: str) -> Dict[str, Any]:
        if provider == 'gemini':
            return self._generate_with_gemini(prompt)
        elif provider == 'grok':
            return self._generate_with_grok(prompt)
        elif provider == 'anthropic':
            return self._generate_with_anthropic(prompt)
        elif provider == 'huggingface':
            return self._generate_with_huggingface(prompt)
        else:
            return {'error': 'Unsupported provider'}

    def _switch_to_next_provider(self):
        self.current_provider_index = (self.current_provider_index + 1) % len(AVAILABLE_PROVIDERS)
        self.logger.info(f"Switched to next provider: {AVAILABLE_PROVIDERS[self.current_provider_index]}")

    def _generate_with_gemini(self, prompt: str) -> Dict[str, Any]:
        if not self.gemini_model:
            return {'error': 'Gemini API key not configured'}
        try:
            response = self.gemini_model.generate_content(prompt)
            return self._parse_response(response.text)
        except Exception as e:
            return {'error': f'Gemini API call failed: {e}'}

    def _generate_with_grok(self, prompt: str) -> Dict[str, Any]:
        if not self.grok_api_key:
            return {'error': 'Grok API key not configured'}
        
        headers = {
            'Authorization': f'Bearer {self.grok_api_key}',
            'Content-Type': 'application/json'
        }
        data = {
            'model': 'grok-1',
            'messages': [{'role': 'user', 'content': prompt}]
        }
        
        try:
            response = requests.post('https://api.x.ai/v1/chat/completions', headers=headers, json=data, timeout=60)
            response.raise_for_status()
            return self._parse_response(response.json()['choices'][0]['message']['content'])
        except Exception as e:
            return {'error': f'Grok API call failed: {e}'}

    def _generate_with_anthropic(self, prompt: str) -> Dict[str, Any]:
        if not self.anthropic_client:
            return {'error': 'Anthropic API key not configured'}
        try:
            message = self.anthropic_client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=2048,
                messages=[{"role": "user", "content": prompt}]
            )
            return self._parse_response(message.content[0].text)
        except Exception as e:
            return {'error': f'Anthropic API call failed: {e}'}

    def _generate_with_huggingface(self, prompt: str) -> Dict[str, Any]:
        if not self.huggingface_api_key or not self.huggingface_model:
            return {'error': 'Hugging Face API key or model not configured'}

        api_url = f"https://api-inference.huggingface.co/models/{self.huggingface_model}"
        headers = {"Authorization": f"Bearer {self.huggingface_api_key}"}
        data = {"inputs": prompt}

        try:
            response = requests.post(api_url, headers=headers, json=data, timeout=60)
            response.raise_for_status()
            generated_text = response.json()[0]['generated_text']
            # Clean up the response if the prompt is included
            if generated_text.startswith(prompt):
                generated_text = generated_text[len(prompt):].strip()
            return self._parse_response(generated_text)
        except Exception as e:
            return {'error': f'Hugging Face API call failed: {e}'}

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
            self.logger.warning("Failed to parse JSON from AI response, returning raw text.")
            return {'content': response_text, 'raw_response': True}

