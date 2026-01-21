import os
import sys

os.chdir(r"C:\Agentdev\A2UI -2\A2ui\samples\agent\adk\restaurant_finder")
sys.path.insert(0, r"C:\Agentdev\A2UI -2\A2ui\samples\agent\adk\restaurant_finder")

# Set environment variables before importing
os.environ["ADK_SUPPRESS_GEMINI_LITELLM_WARNINGS"] = "true"

if __name__ == "__main__":
    from __main__ import main
    sys.argv = ["server.py", "--host", "0.0.0.0", "--port", "10005"]
    main()
