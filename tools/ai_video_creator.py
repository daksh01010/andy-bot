# D:\ANDY-Agent\tools\ai_video_creator.py

import moviepy.editor as mpy
from moviepy.video.fx.all import resize
from moviepy.video.VideoClip import TextClip
import random

import os
import random
import requests
import json
import time
from moviepy.editor import *
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from config.config import config
from utils.logger import Logger

class AIVideoCreator:
    """
    🔥 VIRAL VIDEO GENERATOR 🔥
    Professional AI Video Creator for viral YouTube Shorts.
    Features:
    - Dynamic text animations with emojis
    - Bold 3-second hooks
    - Stock footage from Pexels/Unsplash
    - AI-generated scene images
    - Fast jump-cuts and transitions
    - Trending background music
    - Modern visual effects
    """
    def __init__(self, logger: Logger):
        """
        Enhance video creation with professional templates
        and visual effects.
        """
        self.logger = logger
        self.config = config
        self.output_dir = "generated_videos"
        self.assets_dir = "video_assets"
        self.temp_dir = "temp_assets"
        
        for directory in [self.output_dir, self.assets_dir, self.temp_dir]:
            os.makedirs(directory, exist_ok=True)
        
        # Video settings - OPTIMIZED FOR STABILITY
        self.video_size = (720, 1280)  # Lower resolution to prevent crashes
        self.fps = 24  # Lower FPS for stability
        self.min_duration = 15  # Minimum 15 seconds
        self.max_duration = 600  # Long-form limit (10 minutes)
        
        # Visual effects settings
        self.colors = {
            'primary': ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FECA57'],
            'gradients': [((255, 107, 107), (255, 195, 87)), ((78, 205, 196), (69, 183, 209)),
                         ((150, 206, 180), (254, 202, 87)), ((255, 154, 162), (255, 183, 178))]
        }
        
        # Trending emojis for engagement
        self.trending_emojis = ['🔥', '💯', '✨', '⚡', '🚀', '💥', '🎯', '👑', '💎', '🔮', 
                               '🎪', '🎭', '🌟', '💫', '⭐', '🎉', '🎊', '🤯', '😱', '🤩']
        
        # Pexels API for stock footage (free tier)
        self.pexels_api_key = self.config.pexels_api_key if hasattr(self.config, 'pexels_api_key') else None

    def generate_voiceover(self, text, lang='en'):
        """
        Generates a high-quality voiceover using multiple TTS engines with fallback.
        Priority: Edge-TTS > pyttsx3 > gTTS
        """
        self.logger.info("Generating voiceover with enhanced TTS...")
        audio_path = os.path.join(self.temp_dir, "voiceover.mp3")
        
        # Method 1: Try Edge-TTS (Microsoft's high-quality TTS)
        if self._try_edge_tts(text, audio_path, lang):
            return audio_path
            
        # Method 2: Try local pyttsx3 (offline, decent quality)
        if self._try_pyttsx3(text, audio_path):
            return audio_path
            
        # Method 3: Fallback to gTTS (online, basic quality)
        if self._try_gtts(text, audio_path, lang):
            return audio_path
            
        self.logger.error("All TTS methods failed")
        return None
    
    def _try_edge_tts(self, text, audio_path, lang='en'):
        """
        Try Edge-TTS for high-quality voice synthesis.
        """
        try:
            import asyncio
            from edge_tts import Communicate
            
            self.logger.info("🎤 Using Edge-TTS (High Quality)")
            
            # Select voice based on language
            voice_map = {
                'en': 'en-US-AriaNeural',  # Female, clear
                'en-us': 'en-US-JennyMultilingualNeural',  # Very natural
                'en-male': 'en-US-RyanMultilingualNeural',  # Male voice
            }
            voice = voice_map.get(lang, 'en-US-AriaNeural')
            
            async def generate_speech():
                communicate = Communicate(text, voice)
                await communicate.save(audio_path)
            
            # Run the async function
            asyncio.run(generate_speech())
            
            if os.path.exists(audio_path) and os.path.getsize(audio_path) > 0:
                self.logger.success("✅ Edge-TTS voiceover generated successfully")
                return True
                
        except ImportError:
            self.logger.warning("Edge-TTS not installed. Install with: pip install edge-tts")
        except Exception as e:
            self.logger.warning(f"Edge-TTS failed: {e}")
        return False
    
    def _try_pyttsx3(self, text, audio_path):
        """
        Try pyttsx3 for local TTS (works offline).
        """
        try:
            import pyttsx3
            
            self.logger.info("🎙️ Using pyttsx3 (Local TTS)")
            engine = pyttsx3.init()
            
            # Configure voice settings
            voices = engine.getProperty('voices')
            if voices:
                # Try to use a female voice if available
                for voice in voices:
                    if 'female' in voice.name.lower() or 'aria' in voice.name.lower():
                        engine.setProperty('voice', voice.id)
                        break
                else:
                    engine.setProperty('voice', voices[0].id)
            
            # Set speech rate and volume
            engine.setProperty('rate', 180)  # Speed
            engine.setProperty('volume', 0.9)  # Volume
            
            # Save to file
            wav_path = audio_path.replace('.mp3', '.wav')
            engine.save_to_file(text, wav_path)
            engine.runAndWait()
            
            # Convert WAV to MP3 if possible
            if os.path.exists(wav_path):
                try:
                    from pydub import AudioSegment
                    audio = AudioSegment.from_wav(wav_path)
                    audio.export(audio_path, format="mp3")
                    os.remove(wav_path)  # Clean up WAV file
                except ImportError:
                    # If pydub not available, just rename WAV to MP3
                    os.rename(wav_path, audio_path)
                
                self.logger.success("✅ pyttsx3 voiceover generated successfully")
                return True
                
        except ImportError:
            self.logger.warning("pyttsx3 not installed. Install with: pip install pyttsx3")
        except Exception as e:
            self.logger.warning(f"pyttsx3 failed: {e}")
        return False
    
    def _try_gtts(self, text, audio_path, lang='en'):
        """
        Fallback to gTTS (Google Text-to-Speech).
        """
        try:
            from gtts import gTTS
            
            self.logger.info("🌐 Using gTTS (Fallback)")
            tts = gTTS(text=text, lang=lang, slow=False)
            tts.save(audio_path)
            
            if os.path.exists(audio_path) and os.path.getsize(audio_path) > 0:
                self.logger.success("✅ gTTS voiceover generated successfully")
                return True
                
        except Exception as e:
            self.logger.warning(f"gTTS failed: {e}")
        return False

    def get_pexels_video(self, query, size):
        """
        Fetches a stock video from Pexels based on a query.
        """
        if not self.pexels_api_key:
            self.logger.warning("Pexels API key not configured. Skipping stock video.")
            return None

        headers = {"Authorization": self.pexels_api_key}
        params = {"query": query, "per_page": 1, "orientation": "portrait"}
        try:
            response = requests.get("https://api.pexels.com/videos/search", headers=headers, params=params, timeout=10)
            response.raise_for_status()
            videos = response.json().get('videos', [])
            if not videos:
                self.logger.warning(f"No videos found for query: {query}")
                return None
                
            video_files = videos[0].get('video_files', [])
            if not video_files:
                self.logger.warning(f"No video files found for query: {query}")
                return None
                
            # Get a reasonably sized HD video file (avoid huge UHD files)
            video_url = None
            file_info = None
            
            # ONLY select HD quality videos for professional content
            for f in video_files:
                quality = f.get('quality', '')
                width = f.get('width', 0)
                height = f.get('height', 0)
                if quality == 'hd' and width >= 1080 and height >= 1920:  # Require HD vertical videos
                    video_url = f['link']
                    file_info = f
                    break
            
            # If no HD found, try standard but prefer higher resolution
            if not video_url:
                for f in video_files:
                    width = f.get('width', 0)
                    if width >= 720:  # At least 720p
                        video_url = f['link']
                        file_info = f
                        break
                        
            # Last resort - use first available
            if not video_url:
                video_url = video_files[0]['link']
                file_info = video_files[0]
                
            quality = file_info.get('quality', 'unknown')
            width = file_info.get('width', 'unknown')
            height = file_info.get('height', 'unknown')
            
            video_path = os.path.join(self.temp_dir, f"{query.replace(' ', '_').replace('/', '_')}.mp4")
            
            # Start download with progress tracking
            print(f"📹 Downloading HD video: {query}")
            print(f"🎯 Quality: {quality} | Resolution: {width}x{height}")
            
            start_time = time.time()
            video_response = requests.get(video_url, stream=True, timeout=30)
            video_response.raise_for_status()
            
            # Get file size if available
            total_size = int(video_response.headers.get('content-length', 0))
            if total_size > 0:
                print(f"📦 File size: {total_size / (1024*1024):.1f} MB")
            
            downloaded = 0
            with open(video_path, 'wb') as f:
                for chunk in video_response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0:
                            progress = (downloaded / total_size) * 100
                            print(f"\r⏬ Download progress: {progress:.1f}% ({downloaded/(1024*1024):.1f}/{total_size/(1024*1024):.1f} MB)", end="", flush=True)
            
            download_time = time.time() - start_time
            print(f"\n✅ Downloaded in {download_time:.1f}s: {video_path}")
            self.logger.success(f"Downloaded Pexels video: {video_path} ({downloaded/(1024*1024):.1f} MB)")
            clip = VideoFileClip(video_path)
            
            # Limit video length to avoid memory issues
            if clip.duration > 10:
                clip = clip.subclip(0, 10)
                
            return clip
            
        except Exception as e:
            self.logger.error(f"Failed to fetch video from Pexels: {e}")
            return None

    def create_dynamic_text_overlay(self, text, duration, effect='zoom_in'):
        """
        Creates a modern, animated text overlay using PIL (no ImageMagick needed).
        """
        try:
            # Create a PIL image with text
            img_width, img_height = self.video_size
            img = Image.new('RGBA', (img_width, img_height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            
            # Try to load a font, fallback to default
            try:
                font = ImageFont.truetype("arial.ttf", 80)
            except (OSError, IOError):
                font = ImageFont.load_default()
            
            # Add emojis and format text
            emoji = random.choice(['🔥', '💯', '✨', '⚡', '🚀', '💥'])
            text_with_emoji = f"{emoji} {text.upper()} {emoji}"
            
            # Get text size and center it
            bbox = draw.textbbox((0, 0), text_with_emoji, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            
            x = (img_width - text_width) // 2
            y = (img_height - text_height) // 2
            
            # Draw text with outline effect
            outline_width = 3
            for adj in range(-outline_width, outline_width+1):
                for adj2 in range(-outline_width, outline_width+1):
                    draw.text((x+adj, y+adj2), text_with_emoji, font=font, fill='black')
            
            # Draw main text
            draw.text((x, y), text_with_emoji, font=font, fill='white')
            
            # Save image temporarily
            temp_img_path = os.path.join(self.temp_dir, f"text_overlay_{random.randint(1000, 9999)}.png")
            img.save(temp_img_path)
            
            # Create ImageClip from the generated image
            text_clip = ImageClip(temp_img_path).set_duration(duration)
            
            # Apply effects
            if effect == 'zoom_in':
                try:
                    from moviepy.video.fx.all import resize
                    text_clip = text_clip.set_position('center').fx(resize, lambda t: 1 + 0.1 * t)
                    text_clip = text_clip.crossfadein(0.5).crossfadeout(0.5)
                except ImportError:
                    # Fallback to basic positioning if resize fx not available
                    text_clip = text_clip.set_position('center')
            elif effect == 'slide_in':
                text_clip = text_clip.set_position(lambda t: ('center', max(100, 960 - t * 200)))
            else:
                text_clip = text_clip.set_position('center')
                
            return text_clip
            
        except Exception as e:
            self.logger.warning(f"Failed to create advanced text overlay: {e}")
            # Fallback to simple colored rectangle with basic text info
            color_clip = ColorClip(size=self.video_size, color=random.choice(self.colors['primary']), duration=duration)
            return color_clip.set_position('center')

    def get_background_music(self):
        """
        Downloads royalty-free background music.
        """
        music_path = os.path.join(self.assets_dir, "background_music.mp3")
        if not os.path.exists(music_path):
            self.logger.info("Downloading royalty-free background music...")
            try:
                # Use a simple tone generator as fallback if music fails
                url = "https://www.soundjay.com/misc/sounds/bell-ringing-05.mp3"
                response = requests.get(url)
                response.raise_for_status()
                with open(music_path, 'wb') as f:
                    f.write(response.content)
                self.logger.success("Background music downloaded.")
            except Exception as e:
                self.logger.error(f"Failed to download music: {e}")
                return None
        return music_path

    def create_video_from_script(self, script_details: dict):
        """
        Creates a complete short-form video from the provided script details.
        """
        self.logger.info("Starting enhanced video creation process...")
        
        topic = script_details.get('seo_title', 'Untitled Video')
        script_text = script_details.get('video_script', 'No script provided.')
        scenes = script_details.get('visual_plan', [])
        
        # Fallback if no scenes provided
        if not scenes:
            scenes = [topic, "AI Technology", "Future Trends", "Innovation", "Deep Dive Lecture", "Interactive Q&A"]

        voiceover_path = self.generate_voiceover(script_text)
        if not voiceover_path:
            return None
        voiceover_clip = AudioFileClip(voiceover_path)
        
        # Ensure minimum 15 seconds duration
        if voiceover_clip.duration < self.min_duration:
            print(f"⏱️ Extending audio from {voiceover_clip.duration:.1f}s to {self.min_duration}s")
            # Loop the audio to reach minimum duration
            loops_needed = int(self.min_duration / voiceover_clip.duration) + 1
            voiceover_clip = concatenate_audioclips([voiceover_clip] * loops_needed).subclip(0, self.min_duration)
        
        video_duration = voiceover_clip.duration
        print(f"🎵 Final audio duration: {video_duration:.1f}s")

        scene_clips = []
        scene_duration = video_duration / len(scenes) if scenes else 15

        for i, scene_text in enumerate(scenes):
            self.logger.info(f"Creating scene {i+1}/{len(scenes)}: {scene_text}")
            background_clip = self.get_pexels_video(scene_text, self.video_size)
            if not background_clip:
                # Create colorful gradient background as fallback
                gradient_color = random.choice(self.colors['primary'])
                background_clip = ColorClip(size=self.video_size, color=gradient_color, duration=scene_duration)
            else:
                background_clip = background_clip.resize(self.video_size).set_duration(scene_duration)
            
            text_overlay = self.create_dynamic_text_overlay(scene_text, duration=scene_duration)
            scene_clip = CompositeVideoClip([background_clip, text_overlay])
            scene_clips.append(scene_clip.set_duration(scene_duration))

        if not scene_clips:
            # Emergency fallback
            fallback_clip = ColorClip(size=self.video_size, color='#FF6B6B', duration=self.min_duration)
            text_overlay = self.create_dynamic_text_overlay(topic, duration=self.min_duration)
            scene_clips = [CompositeVideoClip([fallback_clip, text_overlay])]

        final_clip = concatenate_videoclips(scene_clips, method="compose")
        
        # Ensure audio and video durations precisely match before combining
        if abs(final_clip.duration - voiceover_clip.duration) > 0.05: # If difference is small, ignore, else adjust.
            self.logger.warning(f"Mismatch! Video: {final_clip.duration:.2f}s, Audio: {voiceover_clip.duration:.2f}s. Adjusting audio.")
            # Adjust audio to fit the video's calculated duration
            if voiceover_clip.duration < final_clip.duration:
                voiceover_clip = voiceover_clip.fx(afx.audio_loop, duration=final_clip.duration)
            else:
                voiceover_clip = voiceover_clip.subclip(0, final_clip.duration)
        final_clip = final_clip.set_audio(voiceover_clip)

        # Add professional audio composition
        music_path = self.get_background_music()
        if music_path:
            try:
                music_clip = AudioFileClip(music_path).fx(afx.volumex, 0.2) # Lower music volume
                
                # Ensure music duration matches video
                if music_clip.duration > final_clip.duration:
                    music_clip = music_clip.subclip(0, final_clip.duration)
                else:
                    music_clip = music_clip.fx(afx.audio_loop, duration=final_clip.duration)
                
                # Combine voiceover and music
                composite_audio = CompositeAudioClip([final_clip.audio, music_clip])
                final_clip.audio = composite_audio

            except Exception as e:
                self.logger.warning(f"Failed to add professional background music: {e}")

        final_clip = final_clip.set_fps(self.fps)
        if final_clip.duration > self.max_duration:
            final_clip = final_clip.fx(vfx.speedx, final_clip.duration / self.max_duration)

        output_path = os.path.join(self.output_dir, f"{topic.replace(' ', '_').lower()}_final.mp4")
        self.logger.info(f"Writing final video to: {output_path}")
        
        try:
            print(f"🎬 Compiling final video...")
            print(f"📁 Output: {output_path}")
            print(f"⏱️ Duration: {final_clip.duration:.1f}s")
            
            # Set temp directory to D: drive for MoviePy
            import tempfile
            tempfile.tempdir = self.temp_dir
            
            # Optimize video writing settings for stability
            final_clip.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile=os.path.join(self.temp_dir, 'temp_audio.wav'),
                remove_temp=True,
                threads=os.cpu_count() or 2, # Use more threads
                bitrate='2000k', # Increase bitrate slightly for better quality
                preset='medium', # Better compression
                logger='bar' # Progress bar for feedback
            )
            
            print(f"✅ Video compilation complete!")
            self.logger.success("Viral video created successfully!")
            
            # Clean up temporary files after successful video creation
            self._cleanup_temp_files()
            
            return output_path
        except Exception as e:
            print(f"❌ Video compilation failed: {e}")
            self.logger.error(f"Video creation failed: {e}")
            # Clean up even on failure
            self._cleanup_temp_files()
            return None

    def _cleanup_temp_files(self):
        """
        Deletes all files in the temporary directory, with retries for Windows file locks.
        """
        self.logger.info(f"Cleaning up temporary files in: {self.temp_dir}")
        import gc
        gc.collect() # Force garbage collection to release file handles
        time.sleep(1)

        for i in range(3): # Retry up to 3 times
            all_cleaned = True
            try:
                if not os.path.exists(self.temp_dir) or not os.listdir(self.temp_dir):
                    break # Directory is already empty or gone

                for filename in os.listdir(self.temp_dir):
                    file_path = os.path.join(self.temp_dir, filename)
                    if os.path.isfile(file_path):
                        try:
                            os.remove(file_path)
                            self.logger.info(f"Deleted temp file: {filename}")
                        except OSError as e:
                            all_cleaned = False
                            self.logger.warning(f"Could not delete {filename} on attempt {i+1}: {e}")
                
                if all_cleaned:
                    self.logger.success("Temporary files cleaned up successfully.")
                    return
                else:
                    self.logger.info(f"Retrying cleanup in 2 seconds...")
                    time.sleep(2)

            except Exception as e:
                self.logger.error(f"Error during cleanup attempt {i+1}: {e}")
                time.sleep(2)
        
        if os.path.exists(self.temp_dir) and os.listdir(self.temp_dir):
            self.logger.error("Failed to clean up all temporary files after multiple attempts.")
        else:
            self.logger.success("Temporary files cleaned up successfully.")

