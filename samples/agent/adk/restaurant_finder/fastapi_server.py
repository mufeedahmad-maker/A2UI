#!/usr/bin/env python
"""Direct agent server using FastAPI instead of A2A framework."""

import json
import logging
import os
import sys

os.chdir(os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from agent_executor import RestaurantAgentExecutor
from agent import RestaurantAgent

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(title="Restaurant Agent")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create executor
base_url = "http://0.0.0.0:10005"
executor = RestaurantAgentExecutor(base_url=base_url)

# Serve static files
app.mount("/static", StaticFiles(directory="images"), name="static")

@app.get("/.well-known/agent-card.json")
async def get_agent_card():
    """Return the agent card."""
    return JSONResponse({
        "name": "Restaurant Agent",
        "description": "Finds restaurants based on user criteria",
        "url": base_url,
        "version": "1.0.0",
        "supported_content_types": RestaurantAgent.SUPPORTED_CONTENT_TYPES,
        "capabilities": {
            "streaming": True,
            "extensions": ["https://a2ui.org/a2a-extension/a2ui/v0.8"]
        }
    })

@app.post("/sendMessage")
async def send_message(request):
    """Handle message from client."""
    try:
        # This would need proper A2A SDK integration
        logger.info(f"Received message: {request}")
        return {"status": "ok"}
    except Exception as e:
        logger.error(f"Error: {e}")
        return {"error": str(e)}, 500

@app.get("/")
async def root():
    """Root endpoint."""
    return {"status": "ok", "service": "Restaurant Agent"}

if __name__ == "__main__":
    import uvicorn
    logger.info("Starting FastAPI server on 0.0.0.0:10005")
    uvicorn.run(app, host="0.0.0.0", port=10005, log_level="info")
