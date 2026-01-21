#!/usr/bin/env python
"""Minimal Starlette server."""

import logging
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles
from starlette.routing import Route
import uvicorn

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def agent_card(request):
    return JSONResponse({"status": "ok", "message": "Agent running"})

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

try:
    app.mount("/static", StaticFiles(directory="images"), name="static")
except:
    logger.warning("Could not mount static files")

if __name__ == "__main__":
    logger.info("Starting Starlette server on 0.0.0.0:10005")
    uvicorn.run(app, host="0.0.0.0", port=10005, log_level="info")
