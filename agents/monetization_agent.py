from utils.logger import Logger
from config.config import config
import random

class MonetizationAgent:
    """
    Injects monetization elements into the content.
    """
    def __init__(self, logger: Logger):
        self.logger = logger
        self.monetization_config = config.get_monetization_config()

    def add_affiliate_links(self, content_description: str, topic: str) -> str:
        """
        Intelligently adds affiliate links to the content description.
        """
        self.logger.info("Adding affiliate links...")
        
        if not self.monetization_config.get("affiliate_links"):
            self.logger.warning("No affiliate links found in configuration.")
            return content_description

        # Find relevant links for the topic
        relevant_links = []
        for category, links in self.monetization_config["affiliate_links"].items():
            if category.lower() in topic.lower():
                relevant_links.extend(links)
        
        if not relevant_links:
            # Fallback to general links if no topic-specific ones are found
            relevant_links = self.monetization_config["affiliate_links"].get("general", [])

        if not relevant_links:
            self.logger.info("No relevant affiliate links to add for this topic.")
            return content_description

        # Add 1-2 random links
        links_to_add = random.sample(relevant_links, k=min(len(relevant_links), 2))
        
        link_section = "\n\n--- Check out these helpful products! ---\n"
        for link in links_to_add:
            link_section += f"- {link['text']}: {link['url']}\n"
        
        self.logger.success(f"Added {len(links_to_add)} affiliate links.")
        return content_description + link_section

    def add_sponsor_segment(self, script: str) -> str:
        """
        Adds a sponsor segment to the video script.
        """
        # This can be expanded to dynamically fetch sponsor deals
        self.logger.info("Checking for sponsorship opportunities...")
        # Placeholder for now
        return script


