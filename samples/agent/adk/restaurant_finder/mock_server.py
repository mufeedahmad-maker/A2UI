#!/usr/bin/env python
"""Simple mock server for testing the A2UI shell without the A2A agent."""

import json
import logging
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn
import os

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(lifespan=None)

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock restaurant data
RESTAURANTS = [
    {
        "name": "Xi'an Famous Foods",
        "detail": "Spicy and savory hand-pulled noodles.",
        "imageUrl": "http://localhost:10005/static/shrimpchowmein.jpeg",
        "rating": "★★★★☆",
        "infoLink": "[More Info](https://www.xianfoods.com/)",
        "address": "81 St Marks Pl, New York, NY 10003"
    },
    {
        "name": "Han Dynasty",
        "detail": "Authentic Szechuan cuisine.",
        "imageUrl": "http://localhost:10005/static/mapotofu.jpeg",
        "rating": "★★★★☆",
        "infoLink": "[More Info](https://www.handynasty.net/)",
        "address": "90 3rd Ave, New York, NY 10003"
    },
    {
        "name": "RedFarm",
        "detail": "Modern Chinese with a farm-to-table approach.",
        "imageUrl": "http://localhost:10005/static/beefbroccoli.jpeg",
        "rating": "★★★★☆",
        "infoLink": "[More Info](https://www.redfarmnyc.com/)",
        "address": "529 Hudson St, New York, NY 10014"
    },
    {
        "name": "Mott 32",
        "detail": "Upscale Cantonese dining.",
        "imageUrl": "http://localhost:10005/static/springrolls.jpeg",
        "rating": "★★★★★",
        "infoLink": "[More Info](https://mott32.com/newyork/)",
        "address": "111 W 57th St, New York, NY 10019"
    },
    {
        "name": "Hwa Yuan Szechuan",
        "detail": "Famous for its cold noodles with sesame sauce.",
        "imageUrl": "http://localhost:10005/static/kungpao.jpeg",
        "rating": "★★★★☆",
        "infoLink": "[More Info](https://hwayuannyc.com/)",
        "address": "40 E Broadway, New York, NY 10002"
    },
]

@app.get("/.well-known/agent-card.json")
async def agent_card():
    """Return mock agent card."""
    return {
        "name": "Restaurant Agent",
        "description": "Find restaurants",
        "url": "http://localhost:10005",
        "version": "1.0.0",
        "default_input_modes": ["text/plain", "application/json"],
        "default_output_modes": ["text/plain", "application/json", "application/json+a2ui"],
        "capabilities": {
            "streaming": True,
            "extensions": ["https://a2ui.org/a2a-extension/a2ui/v0.8"]
        },
        "skills": [{
            "id": "find_restaurants",
            "name": "Find Restaurants",
            "description": "Find restaurants",
            "tags": ["restaurant"],
            "examples": ["Find top restaurants"]
        }]
    }

@app.post("/tasks")
async def send_message(request: dict):
    """Mock message endpoint."""
    logger.info(f"Received message: {request}")
    
    # Return mock A2UI response with restaurant data
    return {
        "result": {
            "status": {
                "message": {
                    "parts": [{
                        "kind": "data",
                        "data": {
                            "surfacePortals": [{
                                "surfaceId": "restaurants",
                                "surface": {
                                    "components": [{
                                        "id": "restaurant-list",
                                        "type": "Container",
                                        "style": {"layout": "column"},
                                        "children": [
                                            {
                                                "id": f"restaurant-{i}",
                                                "type": "Card",
                                                "data": {
                                                    "title": {
                                                        "content": r["name"]
                                                    },
                                                    "description": {
                                                        "content": r["detail"]
                                                    },
                                                    "metadata": {
                                                        "content": f"{r['rating']} - {r['address']}"
                                                    }
                                                }
                                            }
                                            for i, r in enumerate(RESTAURANTS[:5])
                                        ]
                                    }]
                                }
                            }]
                        },
                        "mimeType": "application/json+a2ui"
                    }]
                }
            }
        }
    }

# Serve static files
app.mount("/static", StaticFiles(directory="images"), name="static")

if __name__ == "__main__":
    logger.info("Starting mock restaurant agent on 0.0.0.0:10005")
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=10005,
        log_level="info",
        use_colors=False,
        interface="auto"
    )
