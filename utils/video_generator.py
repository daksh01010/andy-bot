"""Simple video generator for YouTube Shorts"""

import os
from typing import Dict, Any
from utils.logger import Logger
import tempfile

try:
    from moviepy.editor import ImageSequenceClip, ColorClip
    from PIL import Image, ImageDraw, ImageFont
    import numpy as np
    MOVIEPY_AVAILABLE = True
except ImportError:
    print("MoviePy or PIL not available. Video generation will be disabled.")
    ColorClip = VideoFileClip = ImageSequenceClip = None
    Image = ImageDraw = ImageFont = np = None
    MOVIEPY_AVAILABLE = False

class VideoGenerator:
    def __init__(self, logger: Logger):
        self.logger = logger
        self.output_dir = "generated_videos"
        self.ensure_output_dir()
    
    def ensure_output_dir(self):
        """Create output directory if it doesn't exist"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def create_short_video(self, script_data: Dict[str, Any]) -> str:
        """
        Create a simple YouTube Short video from script data
        
        Args:
            script_data: Dictionary containing 'title', 'script', etc.
            
        Returns:
            Path to the generated video file
        """
        if not MOVIEPY_AVAILABLE:
            self.logger.error("MoviePy is not available. Cannot create video.")
            return None
            
        try:
            self.logger.info("Generating YouTube Short video...")
            
            title = script_data.get('title', 'YouTube Short')
            script = script_data.get('script', 'Generated content')
            
            # Clean up the script - remove stage directions
            clean_script = self._clean_script(script)
            
            # Create video filename
            safe_title = "".join(c for c in title if c.isalnum() or c in (' ', '-', '_')).rstrip()
            safe_title = safe_title.replace(' ', '_')[:50]  # Limit length
            video_filename = f"{self.output_dir}/{safe_title}.mp4"
            
            # Create a text-based video (9:16 aspect ratio for YouTube Shorts)
            width, height = 1080, 1920  # 9:16 aspect ratio
            duration = 15  # Keep it short and simple - 15 seconds
            fps = 24
            
            # Create frames with text overlay
            self.logger.info(f"Creating {duration}s video with text overlay...")
            frames = []
            
            for frame_num in range(int(duration * fps)):
                current_time = frame_num / fps
                
                # Create a black background
                img = Image.new('RGB', (width, height), color=(0, 0, 0))
                draw = ImageDraw.Draw(img)
                
                # Determine what text to show based on time
                if current_time < 3:
                    # Title phase (0-3 seconds)
                    self._draw_centered_text(draw, title, 80, 'yellow', (width, height))
                elif current_time < 12:
                    # Main content phase (3-12 seconds)
                    self._draw_centered_text(draw, clean_script, 50, 'white', (width, height))
                else:
                    # CTA phase (12-15 seconds)
                    self._draw_centered_text(draw, "Like & Subscribe!", 70, 'yellow', (width, height))
                
                frames.append(np.array(img))
            
            # Create video from frames
            self.logger.info(f"Creating video from {len(frames)} frames...")
            video = ImageSequenceClip(frames, fps=fps)
            
            # Write the video file
            self.logger.info(f"Rendering video: {video_filename}")
            video.write_videofile(
                video_filename,
                codec='libx264',
                audio=False,
                verbose=False,
                logger=None
            )
            
            video.close()
            self.logger.info(f"Video created successfully: {video_filename}")
            return video_filename
            
        except Exception as e:
            self.logger.error(f"Failed to create video: {e}")
            return None

    def _draw_centered_text(self, draw_context, text, font_size, color, canvas_size):
        """Helper to draw centered text with PIL"""
        try:
            font = ImageFont.truetype("arial.ttf", font_size)
        except IOError:
            font = ImageFont.load_default()

        # Split text into lines for better readability
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + " " + word if current_line else word
            
            try:
                bbox = draw_context.textbbox((0, 0), test_line, font=font)
                test_width = bbox[2] - bbox[0]
            except AttributeError:
                test_width, _ = draw_context.textsize(test_line, font=font)
            
            if test_width <= canvas_size[0] - 100:  # Leave margin
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        
        if current_line:
            lines.append(current_line)
        
        # Calculate total height
        try:
            bbox = draw_context.textbbox((0, 0), "Ay", font=font)
            line_height = bbox[3] - bbox[1]
        except AttributeError:
            _, line_height = draw_context.textsize("Ay", font=font)
        
        total_height = len(lines) * line_height * 1.2  # Add line spacing
        start_y = (canvas_size[1] - total_height) / 2
        
        # Draw each line
        for i, line in enumerate(lines):
            try:
                bbox = draw_context.textbbox((0, 0), line, font=font)
                line_width = bbox[2] - bbox[0]
            except AttributeError:
                line_width, _ = draw_context.textsize(line, font=font)
                
            x = (canvas_size[0] - line_width) / 2
            y = start_y + i * line_height * 1.2
            
            draw_context.text((x, y), line, font=font, fill=color)
    
    def _clean_script(self, script: str) -> str:
        """Clean script text for video display"""
        # Remove stage directions like [HOOK - 0-3 seconds]
        import re
        clean_script = re.sub(r'\[.*?\]', '', script)
        
        # Remove quotes at the beginning and end
        clean_script = clean_script.strip().strip('"').strip("'")
        
        # Limit length for readability
        if len(clean_script) > 500:
            clean_script = clean_script[:500] + "..."
        
        return clean_script.strip()
    
    def cleanup_old_videos(self, keep_recent: int = 5):
        """Clean up old video files to save space"""
        try:
            if not os.path.exists(self.output_dir):
                return
                
            files = [f for f in os.listdir(self.output_dir) if f.endswith('.mp4')]
            if len(files) <= keep_recent:
                return
                
            # Sort by modification time
            files.sort(key=lambda x: os.path.getmtime(os.path.join(self.output_dir, x)))
            
            # Remove oldest files
            for file in files[:-keep_recent]:
                file_path = os.path.join(self.output_dir, file)
                os.remove(file_path)
                self.logger.info(f"Cleaned up old video: {file}")
                
        except Exception as e:
            self.logger.warning(f"Failed to cleanup old videos: {e}")
