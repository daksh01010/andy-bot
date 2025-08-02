#!/usr/bin/env python3

import os
import sys
import random
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())

from moviepy.editor import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from utils.logger import Logger
from utils.asset_provider import AssetProvider
from utils.content_validator import ContentValidator
import requests
import numpy as np
import cv2

class EnhancedVideoCreator:
    """
    Enhanced video creator with professional quality features:
    - Dynamic gradient backgrounds
    - Animated text with emojis
    - Smooth transitions
    - Background music
    - Better storytelling structure
    """
    
    def __init__(self, logger: Logger):
        self.logger = logger
        self.output_dir = "generated_videos"
        self.temp_dir = "temp_assets"
        
        # Ensure directories exist
        for directory in [self.output_dir, self.temp_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Enhanced settings
        self.video_size = (720, 1280)  # 9:16 aspect ratio for mobile
        self.fps = 30  # Higher FPS for smoother video
        self.duration = 20  # Longer duration for better storytelling
        
        # Rich color palette for gradients
        self.gradient_colors = [
            [(255, 107, 107), (255, 195, 87)],  # Red to Orange
            [(78, 205, 196), (69, 183, 209)],   # Teal to Blue
            [(150, 206, 180), (254, 202, 87)],  # Green to Yellow
            [(255, 154, 162), (255, 183, 178)], # Pink gradient
            [(138, 43, 226), (30, 144, 255)],   # Purple to Blue
            [(255, 20, 147), (255, 105, 180)]   # Deep Pink to Hot Pink
        ]
        
        # Engaging emojis for different contexts
        self.emoji_sets = {
            'tech': ['🤖', '💻', '⚡', '🚀', '🔥', '💡', '⭐', '✨'],
            'future': ['🌟', '🔮', '🚀', '💫', '⚡', '🎯', '💎'],
            'ai': ['🧠', '🤖', '💻', '🔬', '⚙️', '💡', '🎓']
        }
        
        # Initialize asset provider and content validator
        self.asset_provider = AssetProvider(logger)
        self.content_validator = ContentValidator(logger)
    
    def create_enhanced_video(self, title, script, topic_keywords=None):
        """Create an enhanced video with professional quality."""
        try:
            self.logger.info(f"Creating enhanced video: {title}")
            
# Generate video using Wan2.1-T2V model API
            video_path = self._generate_video_via_api(script)
            if not video_path:
                self.logger.error("Failed to create video via API")
                return None
            
            # Create engaging scenes based on topic
            scenes = self._generate_dynamic_scenes(title, topic_keywords or ['AI', 'Technology', 'Future'])
            
            video_clips = []
            scene_duration = self.duration / len(scenes)
            
            for i, scene in enumerate(scenes):
                self.logger.info(f"Creating enhanced scene {i+1}/{len(scenes)}: {scene['text']}")
                
                # Create gradient background
                bg_clip = self._create_gradient_background(scene['gradient'], scene_duration)
                
                # Create animated text overlay
                text_clip = self._create_animated_text(scene['text'], scene_duration, scene['emoji_type'])
                
                # Add particle effects (simple version)
                particles_clip = self._create_particle_effect(scene_duration)
                
                # Composite all layers
                scene_clip = CompositeVideoClip([bg_clip, particles_clip, text_clip])
                video_clips.append(scene_clip)
            
            # Add smooth transitions
            final_video = self._apply_transitions(video_clips)
            
            # Enhanced audio composition
            final_video = self._compose_audio(final_video, audio_path)
            
            # Export with high quality settings
            output_path = os.path.join(self.output_dir, f"{title.replace(' ', '_').lower()}_enhanced.mp4")
            self.logger.info(f"Exporting enhanced video to: {output_path}")
            
            final_video.write_videofile(
                output_path,
                fps=self.fps,
                codec='libx264',
                audio_codec='aac',
                bitrate='3000k',  # Higher bitrate for quality
                preset='medium',
                temp_audiofile=os.path.join(self.temp_dir, 'temp_audio_enhanced.wav'),
                remove_temp=True,
                verbose=False,
                logger=None
            )
            
            self.logger.success(f"Enhanced video created successfully: {output_path}")
            
            # Cleanup
            self._cleanup_temp_files()
            
            return output_path
            
        except Exception as e:
            self.logger.error(f"Failed to create enhanced video: {e}")
            return None
    
    def _generate_dynamic_scenes(self, title, keywords):
        """Generate engaging scenes based on content."""
        scenes = [
            {
                'text': f"🔥 {title} 🔥",
                'gradient': random.choice(self.gradient_colors),
                'emoji_type': 'tech'
            },
            {
                'text': "Revolutionary AI",
                'gradient': random.choice(self.gradient_colors),
                'emoji_type': 'ai'
            },
            {
                'text': "Transform Everything",
                'gradient': random.choice(self.gradient_colors),
                'emoji_type': 'future'
            },
            {
                'text': "The Future is NOW!",
                'gradient': random.choice(self.gradient_colors),
                'emoji_type': 'future'
            }
        ]
        return scenes
    
    def _create_gradient_background(self, colors, duration):
        """Create a smooth gradient background."""
        try:
            # Create gradient image
            img = Image.new('RGB', self.video_size, colors[0])
            
            # Simple vertical gradient
            for y in range(self.video_size[1]):
                # Calculate blend ratio
                ratio = y / self.video_size[1]

                # Blend colors
                r = int(colors[0][0] * (1 - ratio) + colors[1][0] * ratio)
                g = int(colors[0][1] * (1 - ratio) + colors[1][1] * ratio)
                b = int(colors[0][2] * (1 - ratio) + colors[1][2] * ratio)

                # Draw line
                draw = ImageDraw.Draw(img)
                draw.line([(0, y), (self.video_size[0], y)], fill=(r, g, b), width=1)
            
            # Save and create clip
            bg_path = os.path.join(self.temp_dir, f"gradient_{random.randint(1000, 9999)}.png")
            img.save(bg_path)
            
            # Add subtle zoom effect
            bg_clip = ImageClip(bg_path).set_duration(duration)
            
            def subtle_zoom(t):
                return 1 + 0.05 * (t / duration)  # Very subtle zoom
            
            bg_clip = bg_clip.resize(subtle_zoom)
            
            return bg_clip
            
        except Exception as e:
            self.logger.warning(f"Failed to create gradient background: {e}")
            # Fallback to solid color
            return ColorClip(size=self.video_size, color=colors[0], duration=duration)
    
    def _create_animated_text(self, text, duration, emoji_type):
        """Create professional animated text with emojis."""
        try:
            img_width, img_height = self.video_size
            img = Image.new('RGBA', (img_width, img_height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # Use best available font
            font_size = 90 if len(text) < 20 else 70
            try:
                font = ImageFont.truetype("impact.ttf", font_size)  # Impact for bold effect
            except:
                try:
                    font = ImageFont.truetype("arialbd.ttf", font_size)
                except:
                    font = ImageFont.load_default()
            
            # Add contextual emojis
            emoji = random.choice(self.emoji_sets.get(emoji_type, self.emoji_sets['tech']))
            enhanced_text = f"{emoji} {text.upper()} {emoji}"
            
            # Calculate positioning
            bbox = draw.textbbox((0, 0), enhanced_text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            x = (img_width - text_width) // 2
            y = (img_height - text_height) // 2
            
            # Create shadow effect (simplified)
            shadow_offset = 3
            draw.text((x + shadow_offset, y + shadow_offset), enhanced_text, font=font, fill='black')
            
            # Main text with bright colors
            main_colors = ['#FFFFFF', '#FFD700', '#FF6B6B', '#00FFFF', '#FF1493']
            main_color = random.choice(main_colors)
            draw.text((x, y), enhanced_text, font=font, fill=main_color)
            
            # Save and create animated clip
            text_path = os.path.join(self.temp_dir, f"text_enhanced_{random.randint(1000, 9999)}.png")
            img.save(text_path)
            
            text_clip = ImageClip(text_path).set_duration(duration)
            
            # Simple zoom animation
            def simple_zoom(t):
                return 0.9 + 0.1 * (t / duration)
            
            # Apply simple animation
            text_clip = text_clip.resize(simple_zoom).set_position('center')
            
            # Add fade effects
            if duration > 1:
                text_clip = text_clip.crossfadein(0.5).crossfadeout(0.5)
            
            return text_clip
            
        except Exception as e:
            self.logger.warning(f"Enhanced text animation failed: {e}")
            # Simple fallback
            return ColorClip(size=(100, 100), color=(255, 255, 255), duration=duration).set_position('center')
    
    def _create_particle_effect(self, duration):
        """Create simple particle effects."""
        try:
            # Create simple moving dots as particles
            particles = []
            
            for i in range(5):  # 5 particles
                # Random particle properties
                x = random.randint(50, self.video_size[0] - 50)
                y = random.randint(50, self.video_size[1] - 50)
                
                # Create small circle
                particle_img = Image.new('RGBA', (20, 20), (0, 0, 0, 0))
                draw = ImageDraw.Draw(particle_img)
                color = random.choice([(255, 255, 255, 100), (255, 215, 0, 120), (0, 255, 255, 100)])
                draw.ellipse([2, 2, 18, 18], fill=color)
                
                particle_path = os.path.join(self.temp_dir, f"particle_{i}_{random.randint(1000, 9999)}.png")
                particle_img.save(particle_path)
                
                # Animate particle
                particle_clip = ImageClip(particle_path).set_duration(duration)
                
                def float_animation(t, start_x=x, start_y=y):
                    new_x = start_x + 20 * (t / duration) * random.choice([-1, 1])
                    new_y = start_y + 30 * (t / duration) * random.choice([-1, 1])
                    return (new_x, new_y)
                
                particle_clip = particle_clip.set_position(float_animation)
                particles.append(particle_clip)
            
            if particles:
                return CompositeVideoClip(particles)
            else:
                return ColorClip(size=(1, 1), color=(0, 0, 0, 0), duration=duration)
                
        except Exception as e:
            self.logger.warning(f"Particle effects failed: {e}")
            return ColorClip(size=(1, 1), color=(0, 0, 0, 0), duration=duration)
    
    def _apply_transitions(self, video_clips):
        """Apply smooth transitions between clips."""
        if len(video_clips) <= 1:
            return concatenate_videoclips(video_clips)
        
        transitioned_clips = []
        transition_duration = 0.8
        
        for i, clip in enumerate(video_clips):
            if i == 0:
                # First clip - fade in
                transitioned_clips.append(clip.crossfadein(transition_duration))
            elif i == len(video_clips) - 1:
                # Last clip - fade out
                transitioned_clips.append(clip.crossfadeout(transition_duration))
            else:
                # Middle clips - crossfade both ways
                transitioned_clips.append(clip.crossfadein(transition_duration/2).crossfadeout(transition_duration/2))
        
        return concatenate_videoclips(transitioned_clips, method="compose")
    
    def _create_enhanced_audio(self, script):
        """Create high-quality audio with better pacing."""
        audio_path = os.path.join(self.temp_dir, "enhanced_voiceover.mp3")
        
        # Enhanced script with better pacing
        enhanced_script = f"{script}... Don't forget to like and subscribe for more amazing AI content!"
        
        try:
            import asyncio
            from edge_tts import Communicate
            
            async def generate_speech():
                # Use a more dynamic voice
                communicate = Communicate(enhanced_script, 'en-US-JennyMultilingualNeural')
                await communicate.save(audio_path)
            
            asyncio.run(generate_speech())
            
            if os.path.exists(audio_path) and os.path.getsize(audio_path) > 0:
                self.logger.success("Enhanced audio generated with Edge-TTS")
                return audio_path
        except Exception as e:
            self.logger.warning(f"Edge-TTS failed: {e}")
        
        # Fallback to gTTS
        try:
            from gtts import gTTS
            tts = gTTS(text=enhanced_script, lang='en', slow=False)
            tts.save(audio_path)
            
            if os.path.exists(audio_path) and os.path.getsize(audio_path) > 0:
                self.logger.success("Enhanced audio generated with gTTS")
                return audio_path
        except Exception as e:
            self.logger.error(f"Audio generation failed: {e}")
        
        return None
    
    def _generate_video_via_api(self, text_prompt):
        """Generate video using Hugging Face API for the Wan2.1-T2V model."""
        try:
            api_key = os.getenv('HUGGINGFACE_API_KEY')
            headers = {
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json'
            }
            data = {
                'inputs': text_prompt,
            }
            response = requests.post(
                "https://api-inference.huggingface.co/models/Wan2.1-T2V-1.3B",
                headers=headers,
                json=data
            )
            
            if response.status_code == 200:
                video_path = os.path.join(self.output_dir, "generated_video.mp4")
                with open(video_path, 'wb') as f:
                    f.write(response.content)
                self.logger.success("Video generated via API")
                return video_path
            else:
                self.logger.error(f"API error: {response.status_code} - {response.text}")
                return None

        except Exception as e:
            self.logger.error(f"Failed to call API: {e}")
            return None


    def _compose_audio(self, video, audio_path):
        """Compose audio with professional mixing."""
        try:
            # Load voiceover
            voiceover = AudioFileClip(audio_path)
            
            # Adjust voiceover to video length
            if voiceover.duration > video.duration:
                voiceover = voiceover.subclip(0, video.duration)
            elif voiceover.duration < video.duration:
                # Loop if needed
                loops = int(video.duration / voiceover.duration) + 1
                voiceover = concatenate_audioclips([voiceover] * loops).subclip(0, video.duration)
            
            # Just use voiceover for now (background music causes issues)
            return video.set_audio(voiceover)
                
        except Exception as e:
            self.logger.warning(f"Audio composition failed: {e}")
            return video
    
    def _add_professional_stock_images(self, topic_keywords, scene_duration):
        """Add professional stock images to scenes"""
        try:
            # Try to fetch images from Pexels/Unsplash
            query = ' '.join(topic_keywords[:2])  # Use first 2 keywords
            
            # Try Pexels first
            pexels_images = self.asset_provider.fetch_from_pexels(query, per_page=3)
            if pexels_images:
                return self._create_image_slideshow(pexels_images, scene_duration)
            
            # Fallback to Unsplash
            unsplash_images = self.asset_provider.fetch_from_unsplash(query, per_page=3)
            if unsplash_images:
                return self._create_image_slideshow(unsplash_images, scene_duration)
            
            # No images found, return None
            return None
            
        except Exception as e:
            self.logger.warning(f"Failed to add stock images: {e}")
            return None
    
    def _create_image_slideshow(self, images, duration):
        """Create a slideshow from stock images"""
        try:
            image_clips = []
            clip_duration = duration / len(images)
            
            for i, image_data in enumerate(images):
                # Download image
                if 'src' in image_data:  # Pexels format
                    image_url = image_data['src']['medium']
                elif 'urls' in image_data:  # Unsplash format
                    image_url = image_data['urls']['regular']
                else:
                    continue
                
                # Download and process image
                response = requests.get(image_url)
                if response.status_code == 200:
                    image_path = os.path.join(self.temp_dir, f"stock_image_{i}.jpg")
                    with open(image_path, 'wb') as f:
                        f.write(response.content)
                    
                    # Create video clip from image
                    img_clip = ImageClip(image_path).set_duration(clip_duration)
                    
                    # Resize to fit video dimensions while maintaining aspect ratio
                    img_clip = img_clip.resize(height=self.video_size[1])
                    
                    # Add Ken Burns effect (zoom and pan)
                    img_clip = self._add_ken_burns_effect(img_clip)
                    
                    image_clips.append(img_clip)
            
            if image_clips:
                return concatenate_videoclips(image_clips)
            else:
                return None
                
        except Exception as e:
            self.logger.warning(f"Failed to create image slideshow: {e}")
            return None
    
    def _add_ken_burns_effect(self, clip):
        """Add Ken Burns zoom and pan effect to image clips"""
        try:
            def ken_burns(t):
                # Calculate zoom factor (1.0 to 1.2)
                zoom = 1.0 + 0.2 * (t / clip.duration)
                return zoom
            
            def pan_position(t):
                # Calculate pan position
                progress = t / clip.duration
                x_offset = int(50 * progress)  # Pan horizontally
                y_offset = int(25 * progress)  # Pan vertically
                return (x_offset, y_offset)
            
            # Apply effects
            clip = clip.resize(ken_burns)
            clip = clip.set_position(pan_position)
            
            return clip
            
        except Exception as e:
            self.logger.warning(f"Ken Burns effect failed: {e}")
            return clip
    
    def _add_advanced_transitions(self, clips):
        """Add advanced transition effects between clips"""
        try:
            if len(clips) <= 1:
                return concatenate_videoclips(clips)
            
            transition_effects = ['crossfade', 'slide', 'zoom', 'spin']
            transitioned_clips = []
            
            for i, clip in enumerate(clips[:-1]):
                current_clip = clip
                next_clip = clips[i + 1]
                
                # Choose random transition effect
                effect = random.choice(transition_effects)
                
                if effect == 'crossfade':
                    # Standard crossfade
                    current_clip = current_clip.crossfadeout(0.5)
                    next_clip = next_clip.crossfadein(0.5)
                
                elif effect == 'slide':
                    # Slide transition
                    current_clip = self._add_slide_out_effect(current_clip)
                    next_clip = self._add_slide_in_effect(next_clip)
                
                elif effect == 'zoom':
                    # Zoom transition
                    current_clip = self._add_zoom_out_effect(current_clip)
                    next_clip = self._add_zoom_in_effect(next_clip)
                
                elif effect == 'spin':
                    # Spin transition
                    current_clip = self._add_spin_effect(current_clip)
                
                transitioned_clips.append(current_clip)
            
            # Add the last clip
            transitioned_clips.append(clips[-1])
            
            return concatenate_videoclips(transitioned_clips)
            
        except Exception as e:
            self.logger.warning(f"Advanced transitions failed: {e}")
            return concatenate_videoclips(clips)
    
    def _add_slide_out_effect(self, clip):
        """Add slide out effect to clip"""
        def slide_out(t):
            progress = t / clip.duration
            if progress > 0.8:  # Start sliding in last 20%
                slide_progress = (progress - 0.8) / 0.2
                x_offset = int(self.video_size[0] * slide_progress)
                return (-x_offset, 'center')
            return 'center'
        
        return clip.set_position(slide_out)
    
    def _add_slide_in_effect(self, clip):
        """Add slide in effect to clip"""
        def slide_in(t):
            progress = t / clip.duration
            if progress < 0.2:  # Slide in during first 20%
                slide_progress = progress / 0.2
                x_offset = int(self.video_size[0] * (1 - slide_progress))
                return (x_offset, 'center')
            return 'center'
        
        return clip.set_position(slide_in)
    
    def _add_zoom_out_effect(self, clip):
        """Add zoom out effect to clip"""
        def zoom_out(t):
            progress = t / clip.duration
            if progress > 0.8:  # Start zooming in last 20%
                zoom_progress = (progress - 0.8) / 0.2
                return 1.0 - (0.3 * zoom_progress)  # Zoom out to 70%
            return 1.0
        
        return clip.resize(zoom_out)
    
    def _add_zoom_in_effect(self, clip):
        """Add zoom in effect to clip"""
        def zoom_in(t):
            progress = t / clip.duration
            if progress < 0.2:  # Zoom in during first 20%
                zoom_progress = progress / 0.2
                return 0.7 + (0.3 * zoom_progress)  # Zoom from 70% to 100%
            return 1.0
        
        return clip.resize(zoom_in)
    
    def _add_spin_effect(self, clip):
        """Add spin effect to clip"""
        try:
            def spin(t):
                progress = t / clip.duration
                if progress > 0.7:  # Spin in last 30%
                    spin_progress = (progress - 0.7) / 0.3
                    return 360 * spin_progress  # Full rotation
                return 0
            
            return clip.rotate(spin)
            
        except Exception as e:
            self.logger.warning(f"Spin effect failed: {e}")
            return clip
    
    def _add_color_grading(self, clip):
        """Add professional color grading to clips"""
        try:
            # Apply color correction using moviepy
            def color_grade(get_frame, t):
                frame = get_frame(t)
                
                # Convert to PIL Image for processing
                img = Image.fromarray(frame)
                
                # Enhance contrast
                enhancer = ImageEnhance.Contrast(img)
                img = enhancer.enhance(1.2)
                
                # Enhance saturation
                enhancer = ImageEnhance.Color(img)
                img = enhancer.enhance(1.1)
                
                # Adjust brightness
                enhancer = ImageEnhance.Brightness(img)
                img = enhancer.enhance(1.05)
                
                return np.array(img)
            
            return clip.fl(color_grade)
            
        except Exception as e:
            self.logger.warning(f"Color grading failed: {e}")
            return clip
    
    def _add_audio_effects(self, audio_clip):
        """Add professional audio effects"""
        try:
            # Add fade in/out
            audio_clip = audio_clip.audio_fadein(0.5).audio_fadeout(0.5)
            
            # Normalize audio levels
            audio_clip = audio_clip.volumex(1.2)
            
            return audio_clip
            
        except Exception as e:
            self.logger.warning(f"Audio effects failed: {e}")
            return audio_clip
    
    def _cleanup_temp_files(self):
        """Clean up temporary files."""
        try:
            for file in os.listdir(self.temp_dir):
                file_path = os.path.join(self.temp_dir, file)
                if os.path.isfile(file_path):
                    try:
                        os.remove(file_path)
                    except:
                        pass  # Ignore cleanup errors
        except Exception as e:
            self.logger.warning(f"Cleanup warning: {e}")

def main():
    """Test the enhanced video creator."""
    logger = Logger("EnhancedVideoTest")
    creator = EnhancedVideoCreator(logger)
    
    title = "AI Revolution 2024"
    script = "Artificial Intelligence is transforming our world at an unprecedented pace. From smart homes to autonomous vehicles, AI is revolutionizing every aspect of our lives. The future of technology is here, and it's more exciting than ever!"
    
    video_path = creator.create_enhanced_video(title, script, ['AI', 'Revolution', 'Future', 'Technology'])
    
    if video_path:
        print(f"🎉 Enhanced video created successfully: {video_path}")
    else:
        print("❌ Enhanced video creation failed")

if __name__ == "__main__":
    main()
