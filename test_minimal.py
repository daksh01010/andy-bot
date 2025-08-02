#!/usr/bin/env python3

import sys
import os
sys.path.append(os.path.dirname(__file__))

from utils.logger import Logger

def test_components():
    logger = Logger()
    logger.info("Testing ANDY components...")
    
    # Test 1: Dashboard
    try:
        logger.info("Testing Dashboard...")
        from dashboard.dashboard import Dashboard
        dashboard = Dashboard()
        logger.success("Dashboard loaded successfully")
    except Exception as e:
        logger.error(f"Dashboard failed: {e}")
    
    # Test 2: Planner
    try:
        logger.info("Testing Planner...")
        from agents.planner.planner import Planner
        planner = Planner(logger)
        logger.success("Planner loaded successfully")
    except Exception as e:
        logger.error(f"Planner failed: {e}")
    
    # Test 3: Content Writer
    try:
        logger.info("Testing Content Writer...")
        from agents.content_writer.content_writer import ContentWriter
        content_writer = ContentWriter(logger)
        logger.success("Content Writer loaded successfully")
    except Exception as e:
        logger.error(f"Content Writer failed: {e}")
    
    # Test 4: Poster
    try:
        logger.info("Testing Poster...")
        from agents.poster.poster import Poster
        poster = Poster(logger, dashboard)
        logger.success("Poster loaded successfully")
    except Exception as e:
        logger.error(f"Poster failed: {e}")
    
    logger.info("Component testing complete!")

if __name__ == "__main__":
    test_components()
