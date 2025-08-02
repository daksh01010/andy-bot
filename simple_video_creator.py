#!/usr/bin/env python3

import os
import sys
import random
import time
from pathlib import Path

sys.path.insert(0, os.getcwd())

from moviepy.editor import *
from PIL import Image, ImageDraw, ImageFont
from utils.logger import Logger
import requests

class SimpleVideoCreator:
    """
    Simplified, stable video creator focused on reliability over complexity.
    """
    
    def __init__(self, logger: Logger):
        self.logger = logger
        self.output_dir = "generated_videos"
        self.temp_dir = "temp_assets"
        
        # Ensure directories exist
        for directory in [self.output_dir, self.temp_dir]:
            os.makedirs(directory, exist_ok=True)
        
# Settings for enhanced video
        self.video_size = (720, 1280)  # 9:16 aspect ratio
        self.fps = 24
        self.duration = 15  # Fixed 15 seconds

        # Pexels API key
        self.pexels_api_key = "YOUR_PEXELS_API_KEY"  # Ensure to replace with your Pexels API Key
        
        self.colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57']
    
    def create_simple_video(self, title, script):
        """Create a simple but effective video with text and colors."""
        try:
            self.logger.info(f"Creating simple video: {title}")
            
            # Generate a simple voiceover
            audio_path = self._create_simple_audio(script)
            if not audio_path:
                self.logger.error("Failed to create audio")
                return None
            
            # Create visual components
            video_clips = []
            
            # Create 3 scenes with different colors and text
            scenes = [
                {"text": title, "color": random.choice(self.colors)},
                {"text": "AI Technology", "color": random.choice(self.colors)},
                {"text": "The Future is Here!", "color": random.choice(self.colors)}
            ]
            
            scene_duration = self.duration / len(scenes)
            
            for i, scene in enumerate(scenes):
                self.logger.info(f"Creating scene {i+1}: {scene['text']}")
                
                # Fetch stock videos using Pexels API
                bg_clip = self.get_stock_video(scene['text'], self.video_size, scene_duration) or \
                           ColorClip(size=self.video_size, color=(255, 255, 255), duration=scene_duration)  # Fallback to white background
                
                # Create text overlay
                text_clip = self._create_text_clip(scene['text'], scene_duration)
                
                # Composite the scene
                scene_clip = CompositeVideoClip([bg_clip, text_clip])
                video_clips.append(scene_clip)
            
            # Add transitions between scenes
            if len(video_clips) > 1:
                transitioned_clips = []
                for i, clip in enumerate(video_clips):
                    if i == 0:
                        # First clip - fade in
                        transitioned_clips.append(clip.crossfadein(0.5))
                    elif i == len(video_clips) - 1:
                        # Last clip - fade out
                        transitioned_clips.append(clip.crossfadeout(0.5))
                    else:
                        # Middle clips - crossfade
                        transitioned_clips.append(clip.crossfadein(0.3).crossfadeout(0.3))
                
                final_video = concatenate_videoclips(transitioned_clips, method="compose")
            else:
                final_video = concatenate_videoclips(video_clips, method="compose")
            
            # Add voiceover and background music
            audio_clip = AudioFileClip(audio_path)
            if audio_clip.duration > final_video.duration:
                audio_clip = audio_clip.subclip(0, final_video.duration)
            elif audio_clip.duration < final_video.duration:
                # Loop audio if needed
                loops = int(final_video.duration / audio_clip.duration) + 1
                audio_clip = concatenate_audioclips([audio_clip] * loops).subclip(0, final_video.duration)
            
            # Add background music
            bg_music = self.get_background_music()
            if bg_music:
                try:
                    music_clip = AudioFileClip(bg_music)
                    if music_clip.duration > final_video.duration:
                        music_clip = music_clip.subclip(0, final_video.duration)
                    else:
                        # Loop music if needed
                        music_loops = int(final_video.duration / music_clip.duration) + 1
                        music_clip = concatenate_audioclips([music_clip] * music_loops).subclip(0, final_video.duration)
                    
                    # Lower music volume and composite with voiceover
                    music_clip = music_clip.volumex(0.3)  # 30% volume for background
                    composite_audio = CompositeAudioClip([audio_clip, music_clip])
                    final_video = final_video.set_audio(composite_audio)
                except Exception as e:
                    self.logger.warning(f"Failed to add background music: {e}")
                    final_video = final_video.set_audio(audio_clip)
            else:
                final_video = final_video.set_audio(audio_clip)
            
            # Write to file
            output_path = os.path.join(self.output_dir, f"{title.replace(' ', '_').lower()}_simple.mp4")
            self.logger.info(f"Writing video to: {output_path}")
            
            final_video.write_videofile(
                output_path,
                fps=self.fps,  # Set the FPS explicitly
                codec='libx264',
                audio_codec='aac',
                temp_audiofile=os.path.join(self.temp_dir, 'temp_audio.wav'),
                remove_temp=True,
                verbose=False,
                logger=None  # Disable moviepy logging to prevent crashes
            )
            
            self.logger.success(f"Simple video created successfully: {output_path}")
            
            # Cleanup with retry (Windows file locking issue)
            if os.path.exists(audio_path):
                for attempt in range(3):
                    try:
                        time.sleep(0.5)  # Brief delay
                        os.remove(audio_path)
                        break
                    except Exception as cleanup_error:
                        if attempt == 2:  # Last attempt
                            self.logger.warning(f"Could not cleanup audio file: {cleanup_error}")
            
            return output_path
            
        except Exception as e:
            self.logger.error(f"Failed to create simple video: {e}")
            return None
    def get_stock_video(self, query, size, duration):
        """Fetch stock footage from Pexels based on the query."""
        if not self.pexels_api_key:
            self.logger.warning("No Pexels API key configured.")
            return None

        headers = {"Authorization": self.pexels_api_key}
        params = {"query": query, "per_page": 1, "orientation": "portrait"}

        try:
            response = requests.get("https://api.pexels.com/videos/search", headers=headers, params=params)
            response.raise_for_status()
            videos = response.json().get('videos', [])

            if not videos:
                self.logger.warning(f"No videos found for '{query}'.")
                return None

            video_files = videos[0]['video_files']
            # Select the best quality video file
            video_file = None
            for vf in video_files:
                if vf['quality'] == 'hd':
                    video_file = vf
                    break
            if not video_file:
                video_file = video_files[0]  # Fallback to first available
            
            video_url = video_file['link']
            
            # Download and create video clip
            temp_video_path = os.path.join(self.temp_dir, f"stock_{random.randint(1000, 9999)}.mp4")
            video_response = requests.get(video_url, stream=True)
            video_response.raise_for_status()
            
            with open(temp_video_path, 'wb') as f:
                for chunk in video_response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
            
            video_clip = VideoFileClip(temp_video_path)
            if video_clip.duration > duration:
                video_clip = video_clip.subclip(0, duration)
            video_clip = video_clip.resize(size)
            return video_clip

        except Exception as e:
            self.logger.error(f"Failed to retrieve stock video: {e}")
            return None

    def get_background_music(self):
        """Get or download background music for the video."""
        music_path = os.path.join(self.temp_dir, "background_music.mp3")
        
        # If music already exists, use it
        if os.path.exists(music_path):
            return music_path
        
        try:
            # Download royalty-free music from a free source
            music_urls = [
                "https://www.soundjay.com/misc-sounds/beep-28.mp3",  # Simple beep sound
                "https://www.soundjay.com/misc-sounds/beep-07a.mp3",  # Alternative beep
            ]
            
            for url in music_urls:
                try:
                    response = requests.get(url, timeout=10)
                    response.raise_for_status()
                    
                    with open(music_path, 'wb') as f:
                        f.write(response.content)
                    
                    if os.path.exists(music_path) and os.path.getsize(music_path) > 0:
                        self.logger.success(f"Downloaded background music from {url}")
                        return music_path
                except Exception as e:
                    self.logger.warning(f"Failed to download from {url}: {e}")
                    continue
                    
        except Exception as e:
            self.logger.warning(f"Failed to get background music: {e}")
        
        return None

    def _create_simple_audio(self, script):
        """Create audio using the most stable TTS method available."""
        audio_path = os.path.join(self.temp_dir, "simple_voiceover.mp3")
        
        # Try Edge-TTS first (most stable)
        try:
            import asyncio
            from edge_tts import Communicate
            
            async def generate_speech():
                communicate = Communicate(script, 'en-US-AriaNeural')
                await communicate.save(audio_path)
            
            asyncio.run(generate_speech())
            
            if os.path.exists(audio_path) and os.path.getsize(audio_path) > 0:
                self.logger.success("Audio generated with Edge-TTS")
                return audio_path
        except Exception as e:
            self.logger.warning(f"Edge-TTS failed: {e}")
        
        # Fallback to gTTS
        try:
            from gtts import gTTS
            tts = gTTS(text=script, lang='en', slow=False)
            tts.save(audio_path)
            
            if os.path.exists(audio_path) and os.path.getsize(audio_path) > 0:
                self.logger.success("Audio generated with gTTS")
                return audio_path
        except Exception as e:
            self.logger.error(f"gTTS also failed: {e}")
        
        return None
    
    def _create_text_clip(self, text, duration):
        """Create an enhanced animated text clip with effects."""
        try:
            # Create a high-quality text image
            img_width, img_height = self.video_size
            img = Image.new('RGBA', (img_width, img_height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # Use a better font with larger size
            try:
                # Try to use a bold font
                font = ImageFont.truetype("arialbd.ttf", 80)  # Bold Arial
            except:
                try:
                    font = ImageFont.truetype("arial.ttf", 80)  # Regular Arial larger
                except:
                    font = ImageFont.load_default()
            
            # Add emojis and make text more engaging
            emojis = ['🔥', '⚡', '✨', '🚀', '💥', '🎯']
            emoji = random.choice(emojis)
            enhanced_text = f"{emoji} {text.upper()} {emoji}"
            
            # Calculate text positioning
            bbox = draw.textbbox((0, 0), enhanced_text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            x = (img_width - text_width) // 2
            y = (img_height - text_height) // 2
            
            # Create a gradient-like effect with multiple outlines
            outline_colors = ['black', '#333333', '#666666']
            for i, color in enumerate(outline_colors):
                outline_width = 4 - i
                for adj in range(-outline_width, outline_width + 1):
                    for adj2 in range(-outline_width, outline_width + 1):
                        if adj != 0 or adj2 != 0:
                            draw.text((x + adj, y + adj2), enhanced_text, font=font, fill=color)
            
            # Main text with gradient-like colors
            main_colors = ['white', '#FFFF00', '#FF6B6B', '#4ECDC4']
            main_color = random.choice(main_colors)
            draw.text((x, y), enhanced_text, font=font, fill=main_color)
            
            # Save temporarily
            temp_img_path = os.path.join(self.temp_dir, f"text_{random.randint(1000, 9999)}.png")
            img.save(temp_img_path)
            
            # Create clip with animations
            text_clip = ImageClip(temp_img_path).set_duration(duration)
            
            # Add zoom-in effect
            def zoom_effect(t):
                zoom_factor = 0.8 + 0.2 * (1 + 0.3 * t)  # Start smaller, zoom in
                return zoom_factor
            
            # Apply effects
            text_clip = text_clip.resize(zoom_effect).set_position('center')
            
            # Add fade in/out
            if duration > 1:
                text_clip = text_clip.crossfadein(0.3).crossfadeout(0.3)
            
            return text_clip
            
        except Exception as e:
            self.logger.warning(f"Text overlay failed: {e}")
            # Return empty clip with RGB tuple
            return ColorClip(size=(1, 1), color=(255, 255, 255), duration=duration).set_position('center')

def main():
    """Test the simple video creator."""
    logger = Logger("SimpleVideoTest")
    creator = SimpleVideoCreator(logger)
    
    title = "AI Technology Revolution"
    script = "Welcome to the future of AI technology! This is a revolutionary breakthrough that will change everything. Don't forget to subscribe for more amazing content!"
    
    video_path = creator.create_simple_video(title, script)
    
    if video_path:
        print(f"✅ Video created successfully: {video_path}")
    else:
        print("❌ Video creation failed")

if __name__ == "__main__":
    main()
