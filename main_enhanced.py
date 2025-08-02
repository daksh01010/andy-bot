import schedule
import time
import sys
import os
sys.path.insert(0, os.getcwd())
from datetime import datetime
from agents.orchestrator import Orchestrator
from utils.logger import Logger
from config.config import config

class ANDY_Enhanced:
    """
    Enhanced Autonomous AI Video Content Creator for YouTube and Multi-Platform.
    This version includes monetization features, multi-platform posting,
    affiliate marketing, and advanced content optimization.
    """
    def __init__(self):
        self.logger = Logger()
        self.orchestrator = Orchestrator(self.logger)
        self.logger.info("ANDY Enhanced AI Content Creator initialized with monetization features.")

    def validate_setup(self):
        """
        Validates the system configuration before running.
        """
        self.logger.info("Validating enhanced system configuration...")
        
        validation_errors = config.validate()
        if validation_errors:
            self.logger.error("Configuration validation failed:")
            for error in validation_errors:
                self.logger.error(f"  - {error}")
            return False
        
        # Check platform configurations
        platform_configs = config.get_platform_configs()
        enabled_platforms = [platform for platform, conf in platform_configs.items() if conf.get('enabled')]
        
        if not enabled_platforms:
            self.logger.warning("No platforms are enabled. Please configure at least one platform.")
            return False
        
        self.logger.success(f"System validation passed. Enabled platforms: {', '.join(enabled_platforms)}")
        return True

    def run_enhanced_cycle(self):
        """
        Executes one complete cycle of the enhanced AI content creation process.
        This includes: planning -> content creation -> monetization -> multi-platform posting
        """
        start_time = datetime.now()
        self.logger.info(f"Starting enhanced monetization cycle at {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        try:
            # Execute the complete workflow using the Orchestrator
            self.orchestrator.execute_complete_workflow()
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            self.logger.success(f"Enhanced cycle completed in {duration:.1f} seconds.")
            
        except Exception as e:
            self.logger.error(f"Unexpected error during enhanced cycle: {e}", exc_info=True)

    def start_autonomous_mode(self):
        """
        Starts the autonomous mode where the agent runs daily with enhanced features.
        Uses the schedule library to run at optimal posting times across platforms.
        """
        if not self.validate_setup():
            self.logger.error("Cannot start autonomous mode due to configuration issues.")
            return
        
        self.logger.info("Starting ANDY Enhanced in autonomous mode...")
        self.logger.info("The agent will create monetized content and post across multiple platforms daily.")
        
        # Schedule daily runs at peak engagement times for maximum monetization
        schedule.every().day.at("09:00").do(self.run_enhanced_cycle)  # 9 AM - Morning engagement
        schedule.every().day.at("15:00").do(self.run_enhanced_cycle)  # 3 PM - Afternoon peak
        schedule.every().day.at("20:00").do(self.run_enhanced_cycle)  # 8 PM - Evening prime time
        
        self.logger.info("Scheduled enhanced monetization cycles at 9 AM, 3 PM, and 8 PM daily.")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

    def run_once(self):
        """
        Runs the enhanced content creation cycle once (for testing or manual execution).
        """
        if not self.validate_setup():
            self.logger.error("Cannot run due to configuration issues.")
            return
        
        self.logger.info("Running ANDY Enhanced once...")
        self.run_enhanced_cycle()

    def show_monetization_status(self):
        """
        Shows the current monetization configuration status.
        """
        self.logger.info("=== ANDY Enhanced Monetization Status ===")
        
        # Platform status
        platform_configs = config.get_platform_configs()
        enabled_platforms = []
        disabled_platforms = []
        
        for platform, conf in platform_configs.items():
            if conf.get('enabled'):
                enabled_platforms.append(platform.capitalize())
            else:
                disabled_platforms.append(platform.capitalize())
        
        self.logger.info(f"✅ Enabled Platforms: {', '.join(enabled_platforms) if enabled_platforms else 'None'}")
        self.logger.info(f"❌ Disabled Platforms: {', '.join(disabled_platforms) if disabled_platforms else 'None'}")
        
        # Monetization features
        monetization_config = config.get_monetization_config()
        affiliate_categories = list(monetization_config['affiliate_links'].keys())
        self.logger.info(f"💰 Affiliate Categories: {', '.join(affiliate_categories)}")
        
        active_sponsors = monetization_config['sponsors']['active_deals']
        self.logger.info(f"🤝 Active Sponsors: {len(active_sponsors)} deals configured")
        
        self.logger.info("==========================================")

def main():
    import sys
    
    agent = ANDY_Enhanced()
    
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
        elif sys.argv[1] == "--status":
            # Show monetization status
            agent.show_monetization_status()
        else:
            print("Usage: python main_enhanced.py [--once|--autonomous|--validate|--status]")
            print("  --once: Run the enhanced content creation cycle once")
            print("  --autonomous: Start autonomous daily mode with monetization")
            print("  --validate: Validate configuration only")
            print("  --status: Show monetization and platform status")
    else:
        # Default: run once
        agent.run_once()

if __name__ == "__main__":
    main()
