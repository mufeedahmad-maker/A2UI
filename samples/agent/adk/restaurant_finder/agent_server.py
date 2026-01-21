#!/usr/bin/env python
"""Agent server with explicit stdin handling."""

import sys
import logging
from starlette.applications import Starlette  
from starlette.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware
from starlette.routing import Route
import uvicorn
import asyncio
import signal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def agent_card(request):
    return JSONResponse({"status": "ok"})

routes = [
    Route("/.well-known/agent-card.json", agent_card),
]

app = Starlette(routes=routes, debug=False)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    logger.info("Starting server on 0.0.0.0:10005")
    
    # Prevent the process from being killed
    def handle_signal(signum, frame):
        logger.info(f"Ignoring signal {signum}")
    
    signal.signal(signal.SIGTERM, handle_signal)
    signal.signal(signal.SIGINT, handle_signal)
    
    # Keep stdin open
    try:
        uvicorn.run(app, host="0.0.0.0", port=10005, log_level="info")
    except KeyboardInterrupt:
        logger.info("Interrupted")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        sys.exit(1)
