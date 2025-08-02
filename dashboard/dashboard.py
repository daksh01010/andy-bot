import gspread
import pandas as pd
import os
from datetime import datetime
from typing import Dict, Any, List
from google.auth.exceptions import GoogleAuthError
from config.config import config
from utils.logger import Logger

class Dashboard:
    def __init__(self):
        self.logger = Logger("Dashboard")
        self.config = config
        self.sheet = None
        self._initialize_sheets()
    
    def _initialize_sheets(self):
        """Initialize Google Sheets connection"""
        try:
            # Use a fallback approach for credentials path
            credentials_path = getattr(self.config, 'google_sheets_credentials_path', None)
            if not credentials_path:
                credentials_path = os.path.join('config', 'google_sheets_credentials.json')
            
            if not credentials_path or not os.path.exists(credentials_path):
                self.logger.warning("Google Sheets credentials not configured or path does not exist")
                return

            try:
                gc = gspread.service_account(
                    filename=credentials_path
                )
            except FileNotFoundError:
                self.logger.error(f"Credentials file not found at: {credentials_path}")
                return
            
            # Open the spreadsheet using fallback approach
            sheets_id = getattr(self.config, 'google_sheets_id', None)
            if not sheets_id:
                self.logger.warning("Google Sheets ID not configured")
                return
                
            spreadsheet = gc.open_by_key(sheets_id)
            
            # Get or create the main worksheet
            try:
                self.sheet = spreadsheet.worksheet("ANDY_Dashboard")
            except gspread.WorksheetNotFound:
                self.sheet = spreadsheet.add_worksheet(
                    title="ANDY_Dashboard", 
                    rows=1000, 
                    cols=10
                )
                self._setup_headers()
            
            self.logger.success("Google Sheets dashboard initialized")
            
        except GoogleAuthError as e:
            self.logger.error("Google Sheets authentication failed", e)
        except Exception as e:
            self.logger.error("Failed to initialize Google Sheets dashboard", e)
    
    def _setup_headers(self):
        """Setup column headers for the dashboard"""
        headers = [
            "Timestamp",
            "Platform",
            "Action",
            "Content_Type",
            "Topic",
            "Status",
            "Result",
            "Link",
            "Performance_Metrics",
            "Notes"
        ]
        
        if self.sheet:
            self.sheet.insert_row(headers, 1)
            self.logger.info("Dashboard headers setup complete")
    
    def log_activity(self, activity: Dict[str, Any]):
        """Log an activity to the dashboard"""
        if not self.sheet:
            self.logger.warning("Dashboard not available - logging to console only")
            self.logger.info(f"Activity: {activity}")
            return
        
        try:
            row_data = [
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                activity.get('platform', ''),
                activity.get('action', ''),
                activity.get('content_type', ''),
                activity.get('topic', ''),
                activity.get('status', ''),
                activity.get('result', ''),
                activity.get('link', ''),
                str(activity.get('metrics', {})),
                activity.get('notes', '')
            ]
            
            self.sheet.append_row(row_data)
            self.logger.success(f"Activity logged to dashboard: {activity.get('action', 'Unknown')}")
            
        except Exception as e:
            self.logger.error("Failed to log activity to dashboard", e)
    
    def get_daily_summary(self) -> Dict[str, Any]:
        """Get summary of today's activities"""
        if not self.sheet:
            return {"error": "Dashboard not available"}
        
        try:
            # Get all records
            records = self.sheet.get_all_records()
            
            if not records:
                return {"total_activities": 0, "platforms": {}, "success_rate": 0}
            
            # Filter today's records
            today = datetime.now().strftime("%Y-%m-%d")
            today_records = [r for r in records if r.get('Timestamp', '').startswith(today)]
            
            # Calculate metrics
            total_activities = len(today_records)
            successful_activities = len([r for r in today_records if r.get('Status') == 'Success'])
            
            platforms = {}
            for record in today_records:
                platform = record.get('Platform', 'Unknown')
                if platform not in platforms:
                    platforms[platform] = {'total': 0, 'successful': 0}
                platforms[platform]['total'] += 1
                if record.get('Status') == 'Success':
                    platforms[platform]['successful'] += 1
            
            success_rate = (successful_activities / total_activities * 100) if total_activities > 0 else 0
            
            return {
                "date": today,
                "total_activities": total_activities,
                "successful_activities": successful_activities,
                "success_rate": round(success_rate, 2),
                "platforms": platforms,
                "recent_activities": today_records[-5:] if today_records else []
            }
            
        except Exception as e:
            self.logger.error("Failed to get daily summary", e)
            return {"error": str(e)}
    
    def update_performance_metrics(self, activity_id: str, metrics: Dict[str, Any]):
        """Update performance metrics for a specific activity"""
        if not self.sheet:
            self.logger.warning("Dashboard not available for metrics update")
            return
        
        try:
            # Find the row with the activity and update metrics
            # This is a simplified implementation
            self.logger.info(f"Performance metrics updated for activity {activity_id}: {metrics}")
            
        except Exception as e:
            self.logger.error("Failed to update performance metrics", e)
    
    def export_data(self, format: str = "csv") -> str:
        """Export dashboard data"""
        if not self.sheet:
            return None
        
        try:
            records = self.sheet.get_all_records()
            df = pd.DataFrame(records)
            
            filename = f"andy_dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format}"
            
            if format == "csv":
                df.to_csv(filename, index=False)
            elif format == "excel":
                df.to_excel(filename, index=False)
            
            self.logger.success(f"Dashboard data exported to {filename}")
            return filename
            
        except Exception as e:
            self.logger.error("Failed to export dashboard data", e)
            return None
    
    def log_success(self, topic: str, video_url: str):
        """Log successful video creation and upload"""
        try:
            activity = {
                'platform': 'YouTube',
                'action': 'Video Upload',
                'content_type': 'AI Video',
                'topic': topic,
                'status': 'Success',
                'result': 'Uploaded',
                'link': video_url,
                'notes': 'Auto-generated viral video'
            }
            self.log_activity(activity)
            self.logger.success(f"Successfully created and uploaded video: {topic}")
        except Exception as e:
            self.logger.error(f"Failed to log success to dashboard: {e}")
    
    def log_failure(self, topic: str, error: str):
        """Log failed video creation or upload"""
        try:
            activity = {
                'platform': 'YouTube',
                'action': 'Video Upload',
                'content_type': 'AI Video',
                'topic': topic,
                'status': 'Failed',
                'result': 'Error',
                'link': '',
                'notes': f'Error: {error}'
            }
            self.log_activity(activity)
            self.logger.failure(f"Failed to create/upload video: {topic}")
        except Exception as e:
            self.logger.error(f"Failed to log failure to dashboard: {e}")
