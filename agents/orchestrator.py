from utils.logger import Logger
from agents.planner.planner import Planner
from agents.content_writer.content_writer import ContentWriter
from agents.monetization_agent import MonetizationAgent
from agents.multi_platform_poster_agent import MultiPlatformPosterAgent
from agents.content_optimizer import ContentOptimizer
from dashboard.dashboard import Dashboard
from config.config import config
from datetime import datetime

class Orchestrator:
    """
    The master agent that orchestrates the entire content creation and monetization workflow.
    """
    def __init__(self, logger: Logger):
        self.logger = logger
        self.dashboard = Dashboard()
        
        # Initialize all sub-agents
        self.planner = Planner(logger)
        self.content_writer = ContentWriter(logger)
        self.content_optimizer = ContentOptimizer(logger)
        self.monetization_agent = MonetizationAgent(logger)
        self.multi_platform_poster = MultiPlatformPosterAgent(logger)
        
        self.logger.info("Orchestrator initialized with all sub-agents including viral optimization.")

    def execute_complete_workflow(self):
        """
        Executes the complete workflow from planning to monetized multi-platform posting.
        """
        start_time = datetime.now()
        self.logger.info(f"Starting complete monetization workflow at {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            # Step 1: Plan the content based on trending topics
            self.logger.info("Step 1: Planning content based on trending topics...")
            tasks = self.planner.plan_daily_tasks()
            
            if not tasks:
                self.logger.warning("No tasks planned. Ending workflow.")
                return
            
            for i, task in enumerate(tasks, 1):
                self.logger.info(f"Processing task {i}/{len(tasks)}: {task['topic']}")
                
                # Step 2: Generate the content
                self.logger.info("Step 2: Creating optimized content...")
                content_task = self.content_writer.create_content(task)
                
                if 'error' in content_task.get('content', {}):
                    self.logger.error(f"Content creation failed for {task['topic']}: {content_task['content']['error']}")
                    continue
                
                # Step 3: Apply monetization strategies
                self.logger.info("Step 3: Applying monetization strategies...")
                content_task = self._apply_monetization(content_task, task['topic'])
                
                # Step 4: Optimize and post to all platforms
                self.logger.info("Step 4: Optimizing content for viral potential and posting to all platforms...")
                results = self._optimize_and_post_to_platforms(content_task)
                
                # Step 5: Log results
                self._log_results(task['topic'], results)
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            self.logger.success(f"Complete workflow finished in {duration:.1f} seconds.")
            
        except Exception as e:
            self.logger.error(f"Workflow failed: {e}", exc_info=True)

    def _apply_monetization(self, content_task: dict, topic: str) -> dict:
        """
        Applies monetization strategies to the content.
        """
        # Add affiliate links to the description
        if 'content' in content_task and 'description' in content_task['content']:
            content_task['content']['description'] = self.monetization_agent.add_affiliate_links(
                content_task['content']['description'], topic
            )
        
        # Add sponsor segments to the script
        if 'content' in content_task and 'script' in content_task['content']:
            content_task['content']['script'] = self.monetization_agent.add_sponsor_segment(
                content_task['content']['script']
            )
        
        return content_task

    def _optimize_and_post_to_platforms(self, content_task: dict) -> dict:
        """
        Optimizes content for each platform and posts simultaneously.
        """
        platform_configs = config.get_platform_configs()
        all_results = {}
        
        # Get enabled platforms
        enabled_platforms = [platform for platform, conf in platform_configs.items() if conf.get('enabled')]
        
        for platform in enabled_platforms:
            self.logger.info(f"Optimizing content for {platform.capitalize()}...")
            
            # Create platform-specific optimized content
            platform_content = self.content_optimizer.optimize_for_virality(
                content_task.copy(), platform  # Use a copy to avoid modifying original
            )
            
            # Post to the specific platform
            if platform == "youtube":
                all_results["youtube"] = self.multi_platform_poster._post_to_youtube(platform_content)
            elif platform == "twitter":
                all_results["twitter"] = self.multi_platform_poster._post_to_twitter(platform_content)
            elif platform == "instagram":
                all_results["instagram"] = self.multi_platform_poster._post_to_instagram(platform_content)
            elif platform == "tiktok":
                all_results["tiktok"] = self.multi_platform_poster._post_to_tiktok(platform_content)
            elif platform == "blogger":
                all_results["blogger"] = self.multi_platform_poster._post_to_blogger(platform_content)
            
            self.logger.info(f"Platform-optimized content posted to {platform.capitalize()}")
        
        return all_results

    def _log_results(self, topic: str, results: dict):
        """
        Logs the results of multi-platform posting.
        """
        for platform, result in results.items():
            if result.get('status') == 'Success':
                self.logger.success(f"Successfully posted to {platform.capitalize()}: {result.get('link', 'N/A')}")
                self.dashboard.log_success(f"{topic} ({platform})", result.get('link', ''))
            else:
                self.logger.error(f"Failed to post to {platform.capitalize()}: {result.get('error', 'Unknown error')}")
                self.dashboard.log_failure(f"{topic} ({platform})", result.get('error', 'Unknown error'))
