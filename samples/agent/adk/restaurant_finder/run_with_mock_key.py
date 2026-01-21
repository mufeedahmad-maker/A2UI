#!/usr/bin/env python3
"""Start the restaurant agent server with mock data."""

import os
import sys

# Set a mock Gemini API key to bypass validation
os.environ["GEMINI_API_KEY"] = "mock-key-for-testing"

# Now import and run the main module
from __main__ import main

if __name__ == "__main__":
    main()
