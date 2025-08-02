import logging
import os
import sys
import re
from datetime import datetime
from typing import Optional

class Logger:
    def __init__(self, name: str = "ANDY", log_level: str = "INFO"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Create logs directory if it doesn't exist
        logs_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
        os.makedirs(logs_dir, exist_ok=True)
        
        # File handler with UTF-8 encoding
        log_file = os.path.join(logs_dir, f"andy_{datetime.now().strftime('%Y%m%d')}.log")
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # Console handler with UTF-8 encoding
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(getattr(logging, log_level.upper()))
        
        # Create formatter that handles Unicode properly
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Set up console encoding for Windows
        if sys.platform == 'win32':
            try:
                # Try to set UTF-8 encoding for console
                import codecs
                sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
                sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')
            except (AttributeError, ImportError):
                # Fallback: remove emojis from messages on Windows
                pass
        
        # Add handlers if they don't exist
        if not self.logger.handlers:
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
    
    def _clean_message(self, message: str) -> str:
        """Clean message for Windows console compatibility"""
        if sys.platform == 'win32':
            # Remove emojis and other Unicode characters that might cause issues
            emoji_pattern = re.compile("["
                                       u"\U0001F600-\U0001F64F"  # emoticons
                                       u"\U0001F300-\U0001F5FF"  # symbols & pictographs
                                       u"\U0001F680-\U0001F6FF"  # transport & map symbols
                                       u"\U0001F1E0-\U0001F1FF"  # flags (iOS)
                                       u"\U00002702-\U000027B0"
                                       u"\U000024C2-\U0001F251"
                                       "]+", flags=re.UNICODE)
            return emoji_pattern.sub(r'', message)
        return message
    
    def log(self, message: str, level: str = "INFO"):
        """General log method"""
        cleaned_message = self._clean_message(message)
        getattr(self.logger, level.lower())(cleaned_message)
    
    def info(self, message: str):
        cleaned_message = self._clean_message(message)
        self.logger.info(cleaned_message)
    
    def warning(self, message: str):
        cleaned_message = self._clean_message(message)
        self.logger.warning(cleaned_message)
    
    def error(self, message: str, exception: Optional[Exception] = None, exc_info=None):
        cleaned_message = self._clean_message(message)
        if exc_info:
            self.logger.error(cleaned_message, exc_info=True)
        elif exception:
            self.logger.error(f"{cleaned_message}: {str(exception)}")
        else:
            self.logger.error(cleaned_message)
    
    def debug(self, message: str):
        cleaned_message = self._clean_message(message)
        self.logger.debug(cleaned_message)
    
    def success(self, message: str):
        """Log success messages"""
        cleaned_message = self._clean_message(message)
        self.logger.info(f"[SUCCESS] {cleaned_message}")
    
    def failure(self, message: str):
        """Log failure messages"""
        cleaned_message = self._clean_message(message)
        self.logger.error(f"[FAILURE] {cleaned_message}")
