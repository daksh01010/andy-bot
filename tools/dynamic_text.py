
    def create_dynamic_text_overlay(self, text, duration, effect='zoom_in'):
        """
        Creates a modern, animated text overlay with emojis.
        """
        font_path = os.path.join(self.assets_dir, "ProximaNova-Bold.ttf")
        if not os.path.exists(font_path):
            self.logger.warning("ProximaNova-Bold.ttf not found. Falling back to default font.")
            font_path = "Arial-Bold"
        
        # Add a random trending emoji
        emoji = random.choice(self.trending_emojis)
        text_with_emoji = f"{emoji} {text} {emoji}"
        
        # Create the text clip
        text_clip = TextClip(text_with_emoji, 
                             fontsize=120, 
                             color='white', 
                             font=font_path, 
                             stroke_color='black', 
                             stroke_width=5,
                             method='caption', 
                             size=(self.video_size[0]*0.8, None))
        
        # Animate the text
        if effect == 'zoom_in':
            text_clip = text_clip.set_position(('center')).set_duration(duration).fx(vfx.zoom_in, duration=duration)
        elif effect == 'slide_in':
            text_clip = text_clip.set_position(lambda t: ('center', 200 + t * 50)).set_duration(duration)
        else:
            text_clip = text_clip.set_position(('center')).set_duration(duration)
            
        return text_clip

