"""Content Validation System with Fact-Checking and Quality Assurance"""

import re
import requests
from typing import Dict, List, Any, Tuple
from utils.logger import Logger
from config.config import config
import json

class ContentValidator:
    def __init__(self, logger: Logger):
        self.logger = logger
        self.config = config
        
        # Quality thresholds
        self.min_word_count = 20
        self.max_word_count = 200
        self.min_engagement_words = ['amazing', 'incredible', 'shocking', 'must-see', 'revolutionary']
        self.spam_indicators = ['click here', 'buy now', 'limited time', 'act fast']
        
    def validate_content(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive content validation"""
        validation_results = {
            'is_valid': True,
            'quality_score': 0.0,
            'issues': [],
            'suggestions': [],
            'fact_check_results': {},
            'seo_score': 0.0,
            'engagement_score': 0.0
        }
        
        try:
            # Extract text content
            script = content.get('video_script', '')
            title = content.get('seo_title', '')
            description = content.get('seo_description', '')
            
            # Basic validation checks
            validation_results.update(self._validate_length(script, title, description))
            validation_results.update(self._validate_quality(script, title))
            validation_results.update(self._validate_seo(title, description, content.get('hashtags', [])))
            validation_results.update(self._validate_engagement(script, title))
            
            # Fact-checking (if enabled)
            if self.config.openai_api_key:
                fact_check = self._fact_check_content(script)
                validation_results['fact_check_results'] = fact_check
                
            # Calculate overall quality score
            validation_results['quality_score'] = self._calculate_quality_score(validation_results)
            
            # Determine if content is valid
            validation_results['is_valid'] = (
                validation_results['quality_score'] >= 0.7 and
                len(validation_results['issues']) == 0
            )
            
        except Exception as e:
            self.logger.error(f"Content validation failed: {e}")
            validation_results['is_valid'] = False
            validation_results['issues'].append(f"Validation error: {str(e)}")
        
        return validation_results
    
    def _validate_length(self, script: str, title: str, description: str) -> Dict[str, Any]:
        """Validate content length requirements"""
        issues = []
        suggestions = []
        
        # Script length validation
        word_count = len(script.split())
        if word_count < self.min_word_count:
            issues.append(f"Script too short: {word_count} words (minimum: {self.min_word_count})")
            suggestions.append("Add more detailed explanation or examples")
        elif word_count > self.max_word_count:
            issues.append(f"Script too long: {word_count} words (maximum: {self.max_word_count})")
            suggestions.append("Condense the script for better engagement")
        
        # Title length validation
        if len(title) < 30:
            issues.append("Title too short for SEO optimization")
            suggestions.append("Expand title with relevant keywords")
        elif len(title) > 100:
            issues.append("Title too long, may be truncated in search results")
            suggestions.append("Shorten title while keeping key information")
        
        # Description length validation
        if len(description) < 100:
            suggestions.append("Consider expanding description for better SEO")
        
        return {'length_issues': issues, 'length_suggestions': suggestions}
    
    def _validate_quality(self, script: str, title: str) -> Dict[str, Any]:
        """Validate content quality"""
        issues = []
        suggestions = []
        quality_indicators = 0
        
        # Check for engagement words
        engagement_count = sum(1 for word in self.min_engagement_words 
                             if word.lower() in script.lower() or word.lower() in title.lower())
        if engagement_count == 0:
            suggestions.append("Add engaging words to increase viewer interest")
        else:
            quality_indicators += min(engagement_count, 3)  # Cap at 3 points
        
        # Check for spam indicators
        spam_count = sum(1 for spam in self.spam_indicators 
                        if spam.lower() in script.lower() or spam.lower() in title.lower())
        if spam_count > 0:
            issues.append(f"Contains {spam_count} spam-like phrases")
            suggestions.append("Remove promotional language that may reduce credibility")
        
        # Check for call-to-action
        cta_patterns = [r'\bsubscribe\b', r'\blike\b', r'\bcomment\b', r'\bshare\b', r'\bfollow\b']
        cta_count = sum(1 for pattern in cta_patterns 
                       if re.search(pattern, script.lower()))
        if cta_count == 0:
            suggestions.append("Add call-to-action to encourage viewer engagement")
        else:
            quality_indicators += min(cta_count, 2)  # Cap at 2 points
        
        # Check for storytelling structure
        if any(word in script.lower() for word in ['first', 'then', 'finally', 'here\'s', 'let me']):
            quality_indicators += 1
        else:
            suggestions.append("Use storytelling structure for better engagement")
        
        return {
            'quality_issues': issues,
            'quality_suggestions': suggestions,
            'quality_indicators': quality_indicators
        }
    
    def _validate_seo(self, title: str, description: str, hashtags: List[str]) -> Dict[str, Any]:
        """Validate SEO optimization"""
        seo_score = 0.0
        suggestions = []
        
        # Title SEO checks
        if any(char.isupper() for char in title):
            seo_score += 0.2  # Title has capitalization
        
        if any(word in title.lower() for word in ['how', 'what', 'why', 'best', 'top']):
            seo_score += 0.2  # Title has question/list words
        
        # Description SEO checks
        if len(description) > 125:
            seo_score += 0.2  # Good description length
        
        if title.lower().split()[0] in description.lower():
            seo_score += 0.1  # Title keyword in description
        
        # Hashtag validation
        if len(hashtags) >= 5:
            seo_score += 0.2  # Good hashtag count
        else:
            suggestions.append(f"Add more hashtags (current: {len(hashtags)}, recommended: 5+)")
        
        # Check for trending keywords
        trending_keywords = ['ai', 'technology', '2024', '2025', 'future', 'new', 'latest']
        keyword_count = sum(1 for keyword in trending_keywords 
                          if keyword in title.lower() or keyword in description.lower())
        if keyword_count > 0:
            seo_score += min(keyword_count * 0.1, 0.3)  # Up to 0.3 points
        
        return {
            'seo_score': min(seo_score, 1.0),
            'seo_suggestions': suggestions
        }
    
    def _validate_engagement(self, script: str, title: str) -> Dict[str, Any]:
        """Validate engagement optimization"""
        engagement_score = 0.0
        suggestions = []
        
        # Hook strength (first 10 words)
        first_words = ' '.join(script.split()[:10]).lower()
        hook_words = ['you', 'want', 'need', 'discover', 'learn', 'secret', 'amazing', 'incredible']
        hook_strength = sum(1 for word in hook_words if word in first_words)
        engagement_score += min(hook_strength * 0.15, 0.3)
        
        if hook_strength == 0:
            suggestions.append("Start with a stronger hook to grab attention immediately")
        
        # Emotional language
        emotional_words = ['amazing', 'incredible', 'shocking', 'unbelievable', 'mind-blowing', 
                          'revolutionary', 'game-changing', 'life-changing']
        emotion_count = sum(1 for word in emotional_words 
                          if word in script.lower() or word in title.lower())
        engagement_score += min(emotion_count * 0.1, 0.2)
        
        # Question usage
        question_count = script.count('?') + title.count('?')
        engagement_score += min(question_count * 0.1, 0.2)
        
        # Urgency indicators
        urgency_words = ['now', 'today', 'immediately', 'quickly', 'fast', 'instant']
        urgency_count = sum(1 for word in urgency_words 
                          if word in script.lower() or word in title.lower())
        engagement_score += min(urgency_count * 0.1, 0.2)
        
        # Personal pronouns (creates connection)
        personal_pronouns = ['you', 'your', 'we', 'us', 'our']
        pronoun_count = sum(script.lower().count(pronoun) for pronoun in personal_pronouns)
        if pronoun_count >= 3:
            engagement_score += 0.1
        else:
            suggestions.append("Use more personal pronouns to connect with viewers")
        
        return {
            'engagement_score': min(engagement_score, 1.0),
            'engagement_suggestions': suggestions
        }
    
    def _fact_check_content(self, script: str) -> Dict[str, Any]:
        """Basic fact-checking using AI"""
        if not self.config.openai_api_key:
            return {'status': 'skipped', 'reason': 'No OpenAI API key'}
        
        try:
            # Extract potential factual claims
            claims = self._extract_claims(script)
            
            if not claims:
                return {'status': 'no_claims', 'verified_claims': []}
            
            # Use AI to verify claims
            prompt = f"""
            Please fact-check the following claims and rate their accuracy from 0-10:
            
            Claims to check:
            {chr(10).join(f"- {claim}" for claim in claims)}
            
            Return JSON format:
            {{
                "results": [
                    {{"claim": "claim text", "accuracy_score": 8, "notes": "verification notes"}},
                ]
            }}
            """
            
            headers = {
                'Authorization': f'Bearer {self.config.openai_api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': 'gpt-4',
                'messages': [{'role': 'user', 'content': prompt}],
                'max_tokens': 1000,
                'temperature': 0.3
            }
            
            response = requests.post(
                'https://api.openai.com/v1/chat/completions',
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result['choices'][0]['message']['content']
                
                # Parse JSON response
                try:
                    fact_check_data = json.loads(content)
                    return {
                        'status': 'completed',
                        'verified_claims': fact_check_data.get('results', [])
                    }
                except json.JSONDecodeError:
                    return {
                        'status': 'error',
                        'reason': 'Could not parse fact-check response'
                    }
            else:
                return {
                    'status': 'error',
                    'reason': f'API request failed: {response.status_code}'
                }
                
        except Exception as e:
            self.logger.error(f"Fact-checking failed: {e}")
            return {'status': 'error', 'reason': str(e)}
    
    def _extract_claims(self, text: str) -> List[str]:
        """Extract potential factual claims from text"""
        # Simple claim extraction based on patterns
        claims = []
        
        # Look for statements with numbers/statistics
        number_pattern = r'[^.!?]*\d+[^.!?]*[.!?]'
        number_sentences = re.findall(number_pattern, text)
        claims.extend([s.strip() for s in number_sentences if len(s.strip()) > 20])
        
        # Look for definitive statements
        definitive_patterns = [
            r'[^.!?]*\b(is|are|will|can|does|has|have)\b[^.!?]*[.!?]',
            r'[^.!?]*\b(always|never|all|every|most|many)\b[^.!?]*[.!?]'
        ]
        
        for pattern in definitive_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            claims.extend([s.strip() for s in matches if len(s.strip()) > 20])
        
        # Remove duplicates and limit
        unique_claims = list(set(claims))[:5]  # Limit to 5 claims for efficiency
        
        return unique_claims
    
    def _calculate_quality_score(self, validation_results: Dict[str, Any]) -> float:
        """Calculate overall quality score"""
        base_score = 0.5  # Start with base score
        
        # Add points for positive indicators
        quality_indicators = validation_results.get('quality_indicators', 0)
        base_score += quality_indicators * 0.05  # Up to 0.25 for quality
        
        # Add SEO score
        seo_score = validation_results.get('seo_score', 0)
        base_score += seo_score * 0.2  # Up to 0.2 for SEO
        
        # Add engagement score
        engagement_score = validation_results.get('engagement_score', 0)
        base_score += engagement_score * 0.25  # Up to 0.25 for engagement
        
        # Subtract points for issues
        issue_count = len(validation_results.get('quality_issues', [])) + len(validation_results.get('length_issues', []))
        base_score -= issue_count * 0.1
        
        # Fact-check bonus
        fact_check = validation_results.get('fact_check_results', {})
        if fact_check.get('status') == 'completed':
            verified_claims = fact_check.get('verified_claims', [])
            if verified_claims:
                avg_accuracy = sum(claim.get('accuracy_score', 5) for claim in verified_claims) / len(verified_claims)
                if avg_accuracy >= 7:
                    base_score += 0.1  # Bonus for accurate content
                elif avg_accuracy < 5:
                    base_score -= 0.2  # Penalty for inaccurate content
        
        return max(0.0, min(1.0, base_score))  # Clamp between 0 and 1
