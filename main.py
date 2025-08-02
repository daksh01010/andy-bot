import schedule
import time
import sys
import os
sys.path.insert(0, os.getcwd())
from datetime import datetime
from agents.planner.planner import Planner
from agents.content_writer.content_writer import ContentWriter
from agents.poster.poster import Poster
from utils.logger import Logger
from dashboard.dashboard import Dashboard
from config.config import config

class ANDY:
    """
    Autonomous AI Video Content Creator for YouTube.
    Researches trending topics, generates engaging video scripts,
    creates videos, and automatically uploads them to YouTube.
    """
    def __init__(self):
        self.logger = Logger()
        self.dashboard = Dashboard()
        self.planner = Planner(self.logger)
        self.content_writer = ContentWriter(self.logger)
        self.poster = Poster(self.logger, self.dashboard)
        self.logger.info("ANDY AI Video Content Creator initialized.")

    def validate_setup(self):
        """
        Validates the system configuration before running.
        """
        self.logger.info("Validating system configuration...")
        
        validation_errors = config.validate()
        if validation_errors:
            self.logger.error("Configuration validation failed:")
            for error in validation_errors:
                self.logger.error(f"  - {error}")
            return False
        
        self.logger.success("System configuration is valid.")
        return True

    def run_daily_cycle(self):
        """
        Executes one complete cycle of the AI content creation process.
        This includes: planning -> content creation -> video generation -> upload
        """
        start_time = datetime.now()
        self.logger.info(f"Starting daily video creation cycle at {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            # Step 1: Plan the daily content based on trending topics
            self.logger.info("Step 1: Planning content based on trending topics...")
            tasks = self.planner.plan_daily_tasks()
            
            if not tasks:
                self.logger.warning("No tasks planned for today. Skipping cycle.")
                return
            
            # Step 2: Process each planned task
            for i, task in enumerate(tasks, 1):
                self.logger.info(f"Processing task {i}/{len(tasks)}: {task['topic']}")
                
                # Step 2a: Generate script and content
                self.logger.info("Step 2: Creating viral video script...")
                content_task = self.content_writer.create_content(task)
                
                if 'error' in content_task.get('content', {}):
                    self.logger.error(f"Content creation failed for {task['topic']}: {content_task['content']['error']}")
                    continue
                
                # Step 3: Generate video and upload to YouTube
                self.logger.info("Step 3: Generating video and uploading to YouTube...")
                upload_result = self.poster.post_content(content_task)
                
                if upload_result['status'] == 'Success':
                    self.logger.success(f"Successfully uploaded video: {upload_result['link']}")
                    # Update dashboard with success
                    self.dashboard.log_success(task['topic'], upload_result['link'])
                else:
                    self.logger.error(f"Upload failed: {upload_result.get('error', 'Unknown error')}")
                    # Update dashboard with failure
                    self.dashboard.log_failure(task['topic'], upload_result.get('error', 'Unknown error'))
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            self.logger.success(f"Daily cycle completed in {duration:.1f} seconds.")
            
        except Exception as e:
            self.logger.error(f"Unexpected error during daily cycle: {e}", exc_info=True)

    def start_autonomous_mode(self):
        """
        Starts the autonomous mode where the agent runs daily.
        Uses the schedule library to run at optimal posting times.
        """
        if not self.validate_setup():
            self.logger.error("Cannot start autonomous mode due to configuration issues.")
            return
        
        self.logger.info("Starting ANDY in autonomous mode...")
        self.logger.info("The agent will create and upload videos daily during peak engagement hours.")
        
        # Schedule daily runs at peak engagement times (3 PM, 6 PM, 8 PM)
        schedule.every().day.at("15:00").do(self.run_daily_cycle)  # 3 PM
        schedule.every().day.at("18:00").do(self.run_daily_cycle)  # 6 PM
        schedule.every().day.at("20:00").do(self.run_daily_cycle)  # 8 PM
        
        self.logger.info("Scheduled daily video creation at 3 PM, 6 PM, and 8 PM.")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

    def run_once(self):
        """
        Runs the content creation cycle once (for testing or manual execution).
        """
        if not self.validate_setup():
            self.logger.error("Cannot run due to configuration issues.")
            return
        
        self.logger.info("Running ANDY once...")
        self.run_daily_cycle()

def main():
    import sys
    
    agent = ANDY()
    
    # Check command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "--once":
            # Run once for testing
            agent.run_once()
        elif sys.argv[1] == "--autonomous":
            # Run in autonomous mode
            agent.start_autonomous_mode()
        elif sys.argv[1] == "--validate":
            # Just validate the configuration
            agent.validate_setup()
        else:
            print("Usage: python main.py [--once|--autonomous|--validate]")
            print("  --once: Run the content creation cycle once")
            print("  --autonomous: Start autonomous daily mode")
            print("  --validate: Validate configuration only")
    else:
        # Default: run once
        agent.run_once()

if __name__ == "__main__":
    main()

