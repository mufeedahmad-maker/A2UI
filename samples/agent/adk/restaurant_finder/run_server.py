#!/usr/bin/env python
"""Script to run the restaurant agent server."""

import sys
import subprocess

if __name__ == "__main__":
    try:
        # Run the main function with arguments
        from __main__ import main
        sys.argv = ["run_server.py", "--host", "0.0.0.0", "--port", "10005"]
        main()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        sys.exit(0)
