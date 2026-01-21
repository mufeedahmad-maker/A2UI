#!/usr/bin/env python
"""Test if uv is killing background processes."""

import time
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logger.info("Starting test loop...")
    for i in range(60):
        logger.info(f"Still running... iteration {i}")
        time.sleep(1)
    logger.info("Done")
