"""Minimal mock restaurant agent server using FastAPI directly."""

import json
import logging
from typing import Any
from fastapi import FastAPI, Request
from starlette.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles
import uvicorn

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://localhost:\d+|http://0\.0\.0\.0:\d+|http://127\.0\.0\.1:\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mock restaurants data
RESTAURANTS = [
    {
        "name": "Peking Duck House",
        "detail": "Traditional Chinese cuisine with signature peking duck",
        "rating": 4.7,
        "address": "123 Main St, New York, NY 10001"
    },
    {
        "name": "Golden Dragon",
        "detail": "Modern Chinese restaurant with dim sum and seafood",
        "rating": 4.5,
        "address": "456 Park Ave, New York, NY 10002"
    },
    {
        "name": "Jade Garden",
        "detail": "Authentic Sichuan cuisine with spicy specialties",
        "rating": 4.6,
        "address": "789 Broadway, New York, NY 10003"
    },
    {
        "name": "Red Lantern",
        "detail": "Cantonese and regional Chinese dishes",
        "rating": 4.4,
        "address": "321 5th Ave, New York, NY 10004"
    },
    {
        "name": "Ming's Palace",
        "detail": "Fine dining Chinese restaurant with award-winning chefs",
        "rating": 4.8,
        "address": "654 Madison Ave, New York, NY 10005"
    }
]


@app.get("/.well-known/agent-card.json")
async def agent_card():
    """Return agent card metadata."""
    return {
        "name": "Restaurant Agent",
        "description": "Mock restaurant finder",
        "url": "http://127.0.0.1:10002",
        "version": "1.0.0"
    }


@app.post("/api/agent/sendMessage")
async def send_message(request: Request):
    """Handle message from A2UI client."""
    try:
        body = await request.json()
        logger.info(f"Received message: {body}")
        
        # Return restaurants as A2UI surface
        surface = {
            "kind": "surface",
            "layout": "list",
            "parts": [
                {
                    "kind": "surface",
                    "layout": "card",
                    "parts": [
                        {"kind": "text", "content": r["name"]},
                        {"kind": "text", "content": f"Rating: {r['rating']} ⭐"},
                        {"kind": "text", "content": r["detail"]},
                        {"kind": "text", "content": f"📍 {r['address']}"}
                    ]
                }
                for r in RESTAURANTS
            ]
        }
        
        return {
            "result": {
                "kind": "task",
                "status": {
                    "state": "completed",
                    "message": {
                        "messageId": body.get("message", {}).get("messageId"),
                        "role": "assistant",
                        "kind": "message",
                        "parts": [
                            {
                                "kind": "data",
                                "data": surface
                            }
                        ]
                    }
                }
            }
        }
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return {"error": {"message": str(e)}}


if __name__ == "__main__":
    logger.info("Starting mock restaurant agent on http://127.0.0.1:10002")
    uvicorn.run(app, host="127.0.0.1", port=10002, log_level="info")
