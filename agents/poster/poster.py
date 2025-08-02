from typing import Dict, Any
from utils.logger import Logger
from dashboard.dashboard import Dashboard
from utils.google_auth import GoogleAuth, YOUTUBE_SCOPES
from tools.ai_video_creator import AIVideoCreator  # Updated import
from config.config import config
import os
from googleapiclient.http import MediaFileUpload

class Poster:
    def __init__(self, logger: Logger, dashboard: Dashboard):
        self.logger = logger
        self.dashboard = dashboard
        self.config = config
        self.video_creator = AIVideoCreator(logger)  # Use the new video creator tool

    def _get_youtube_service(self):
        credentials_path = self.config.google_credentials_path
        token_path = "token_youtube.json"
        
        if not credentials_path or not os.path.exists(credentials_path):
            self.logger.error(f"Google credentials path not configured or not found: {credentials_path}")
            return None
            
        auth = GoogleAuth(credentials_path, token_path, YOUTUBE_SCOPES)
        return auth.build_service('youtube', 'v3')

    def post_content(self, content_task: Dict[str, Any]) -> Dict[str, Any]:
        platform = content_task.get('platform')
        if platform == 'youtube':
            return self._post_to_youtube(content_task)
        else:
            self.logger.warning(f"Posting to platform {platform} is not supported in this workflow.")
            return {'status': 'Skipped', 'reason': f'Unsupported platform: {platform}'}

    def _post_to_youtube(self, task: Dict[str, Any]) -> Dict[str, Any]:
        self.logger.info(f"Initiating YouTube post for topic: {task['topic']}")
        
        content_details = task.get('content')
        if not content_details or 'error' in content_details:
            self.logger.error("Content creation failed or is missing. Aborting post.")
            return {'status': 'Failed', 'error': content_details.get('error', 'No content provided')}

        try:
            # 1. Generate the video from the script and visual plan
            self.logger.info("Calling AI Video Creator...")
            video_path = self.video_creator.create_video_from_script(content_details)
            
            if not video_path or not os.path.exists(video_path):
                self.logger.error("Video file generation failed.")
                return {'status': 'Failed', 'error': 'Video generation resulted in no file'}
            
            # 2. Get authenticated YouTube service
            youtube_service = self._get_youtube_service()
            if not youtube_service:
                return {'status': 'Failed', 'error': 'YouTube service unavailable'}
            
            # 3. Prepare video metadata for upload
            title = content_details.get('seo_title', task['topic'])
            description = content_details.get('seo_description', 'AI-generated video.')
            tags = content_details.get('hashtags', ['#AI', '#Shorts'])
            
            video_body = {
                'snippet': {
                    'title': title[:100],  # Title limit is 100 chars
                    'description': description[:5000],  # Description limit is 5000 chars
                    'tags': tags,
                    'categoryId': self.config.youtube_category_id or '28',  # Default to Science & Technology
                    'defaultLanguage': self.config.video_language,
                    'defaultAudioLanguage': self.config.video_language
                },
                'status': {
                    'privacyStatus': 'public',
                    'selfDeclaredMadeForKids': False
                }
            }
            
            # 4. Upload the video file
            media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype='video/mp4')
            
            self.logger.info(f"Uploading to YouTube: '{title}'")
            insert_request = youtube_service.videos().insert(
                part=",".join(video_body.keys()),
                body=video_body,
                media_body=media
            )
            
            response = insert_request.execute()
            video_id = response['id']
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            
            self.logger.success(f"Successfully uploaded to YouTube! URL: {video_url}")
            
            # 5. Clean up ALL generated content after successful upload
            self._cleanup_all_generated_content(video_path, content_details)
            
            return {'status': 'Success', 'link': video_url}
            
        except Exception as e:
            self.logger.error(f"Failed to post to YouTube: {e}", exc_info=True)
            return {'status': 'Failed', 'error': str(e)}
    
    def _cleanup_all_generated_content(self, video_path: str, content_details: Dict[str, Any]):
        """
        Comprehensive cleanup after successful upload to all platforms.
        Removes all generated files, temp assets, and cached content.
        """
        self.logger.info("🧹 Starting comprehensive cleanup of all generated content...")
        
        import time
        import shutil
        
        cleanup_paths = [
            # Main video file
            video_path,
            
            # Generated videos directory
            "generated_videos",
            
            # Temp assets
            "temp_assets", 
            
            # Video assets (background music, etc.)
            "video_assets"
        ]
        
        files_removed = 0
        errors = []
        
        for path in cleanup_paths:
            try:
                if os.path.isfile(path):
                    # Remove individual file
                    os.remove(path)
                    files_removed += 1
                    self.logger.info(f"✅ Deleted file: {os.path.basename(path)}")
                    
                elif os.path.isdir(path):
                    # Remove directory contents but keep the directory
                    for root, dirs, files in os.walk(path, topdown=False):
                        for file in files:
                            file_path = os.path.join(root, file)
                            try:
                                os.remove(file_path)
                                files_removed += 1
                                self.logger.info(f"✅ Deleted: {file}")
                            except Exception as e:
                                errors.append(f"Failed to delete {file}: {e}")
                        
                        # Remove empty subdirectories
                        for dir in dirs:
                            dir_path = os.path.join(root, dir)
                            try:
                                if not os.listdir(dir_path):  # Only if empty
                                    os.rmdir(dir_path)
                                    self.logger.info(f"✅ Removed empty directory: {dir}")
                            except Exception as e:
                                errors.append(f"Failed to remove directory {dir}: {e}")
                                
            except Exception as e:
                errors.append(f"Failed to process {path}: {e}")
        
        # Clean up any remaining MoviePy temp files
        self._cleanup_moviepy_temp_files()
        
        # Force garbage collection
        import gc
        gc.collect()
        
        if errors:
            self.logger.warning(f"⚠️ Cleanup completed with {len(errors)} errors:")
            for error in errors:
                self.logger.warning(f"  - {error}")
        
        self.logger.success(f"🎉 Cleanup complete! Removed {files_removed} files and freed up disk space.")
    
    def _cleanup_moviepy_temp_files(self):
        """
        Clean up MoviePy temporary files that might be left behind.
        """
        import tempfile
        import glob
        
        try:
            # Clean up system temp directory
            temp_dir = tempfile.gettempdir()
            moviepy_temp_files = glob.glob(os.path.join(temp_dir, "TEMP_MPY_*"))
            
            for temp_file in moviepy_temp_files:
                try:
                    if os.path.isfile(temp_file):
                        os.remove(temp_file)
                        self.logger.info(f"✅ Cleaned MoviePy temp: {os.path.basename(temp_file)}")
                    elif os.path.isdir(temp_file):
                        shutil.rmtree(temp_file)
                        self.logger.info(f"✅ Cleaned MoviePy temp dir: {os.path.basename(temp_file)}")
                except Exception as e:
                    self.logger.warning(f"Could not remove MoviePy temp file {temp_file}: {e}")
                    
        except Exception as e:
            self.logger.warning(f"Error cleaning MoviePy temp files: {e}")
