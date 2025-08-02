import random
from datetime import datetime, timedelta
from typing import Dict, List, Any
from config.config import config
from utils.logger import Logger
from tools.trending_topic_analyzer import TrendingTopicAnalyzer

class Planner:
    def __init__(self, logger: Logger):
        self.logger = logger
        self.config = config
        self.trending_analyzer = TrendingTopicAnalyzer(logger)
        
    def plan_daily_tasks(self) -> List[Dict[str, Any]]:
        """Plan daily video content tasks based on trending topics."""
        self.logger.info("Planning daily video tasks...")
        
        # Select a trending topic for the day
        topic = self.trending_analyzer.analyze_and_select_topic(niche=self.config.agent_niche)
        
        if not topic:
            self.logger.error("Could not determine a topic. Aborting task planning.")
            return []

        # For now, we'll create one video per day. This can be expanded.
        tasks = [{
            'platform': 'youtube',
            'type': 'short_video',
            'topic': topic,
            'scheduled_time': self._calculate_posting_time(),
            'priority': 'high'
        }]
        
        self.logger.success(f"Planned {len(tasks)} video task(s) for today on topic: {topic}")
        return tasks
    
    def _calculate_posting_time(self) -> datetime:
        """Calculate the optimal posting time for a YouTube Short."""
        now = datetime.now()
        
        # Peak hours for shorts are typically afternoon and evening
        optimal_hours = [15, 18, 20]
        base_hour = random.choice(optimal_hours)
        
        # Add randomization to avoid posting at the exact same time every day
        minute_offset = random.randint(0, 59)
        
        scheduled_time = now.replace(
            hour=base_hour,
            minute=minute_offset,
            second=0,
            microsecond=0
        )
        
        # If the scheduled time has already passed for today, schedule it for tomorrow
        if scheduled_time <= now:
            scheduled_time += timedelta(days=1)
            
        self.logger.info(f"Scheduled post time: {scheduled_time.strftime('%Y-%m-%d %H:%M:%S')}")
        return scheduled_time
