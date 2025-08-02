from agents.planner.planner import Planner
from agents.content_writer.content_writer import ContentWriter
from agents.poster.poster import Poster
from utils.logger import Logger

# This script demonstrates how to test individual agents

def test_planner():
    logger = Logger("TestPlanner")
    planner = Planner(logger)
    tasks = planner.plan_daily_tasks()
    print("\n--- Planned Tasks ---")
    for task in tasks:
        print(task)

def test_content_writer():
    logger = Logger("TestContentWriter")
    content_writer = ContentWriter(logger)
    task = {'platform': 'blogger', 'type': 'blog_post', 'topic': 'AI in 2025'}
    content = content_writer.create_content(task)
    print("\n--- Generated Content ---")
    print(content)

def test_poster():
    logger = Logger("TestPoster")
    poster = Poster(logger, dashboard=None)  # Dashboard not needed for this test
    content = {'platform': 'blogger', 'content': {'title': 'Test Post', 'body_html': '<p>Test</p>'}}
    result = poster.post_content(content)
    print("\n--- Posting Result ---")
    print(result)

if __name__ == "__main__":
    print("--- Running Agent Tests ---")
    test_planner()
    test_content_writer()
    test_poster()

