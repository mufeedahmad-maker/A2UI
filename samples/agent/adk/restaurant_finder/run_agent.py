import asyncio
import logging
import os
import sys
import signal

os.chdir(os.path.dirname(__file__))
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
from a2a.server.apps import A2AStarletteApplication
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill
from a2ui.a2ui_extension import get_a2ui_agent_extension
from agent import RestaurantAgent
from agent_executor import RestaurantAgentExecutor
from starlette.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles
import uvicorn

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def lifespan(app):
    """Custom lifespan to prevent auto-shutdown."""
    logger.info("Application startup")
    yield
    logger.info("Application shutdown")

def create_app():
    """Create and configure the application."""
    try:
        if not os.getenv("GOOGLE_GENAI_USE_VERTEXAI") == "TRUE":
            if not os.getenv("GEMINI_API_KEY"):
                logger.error("GEMINI_API_KEY not set")
                sys.exit(1)

        host = "0.0.0.0"
        port = 10005
        base_url = f"http://{host}:{port}"

        capabilities = AgentCapabilities(
            streaming=True,
            extensions=[get_a2ui_agent_extension()],
        )
        skill = AgentSkill(
            id="find_restaurants",
            name="Find Restaurants Tool",
            description="Helps find restaurants",
            tags=["restaurant", "finder"],
            examples=["Find me top restaurants"],
        )

        agent_card = AgentCard(
            name="Restaurant Agent",
            description="Finds restaurants",
            url=base_url,
            version="1.0.0",
            default_input_modes=RestaurantAgent.SUPPORTED_CONTENT_TYPES,
            default_output_modes=RestaurantAgent.SUPPORTED_CONTENT_TYPES,
            capabilities=capabilities,
            skills=[skill],
        )

        agent_executor = RestaurantAgentExecutor(base_url=base_url)
        request_handler = DefaultRequestHandler(
            agent_executor=agent_executor,
            task_store=InMemoryTaskStore(),
        )
        server = A2AStarletteApplication(
            agent_card=agent_card, http_handler=request_handler
        )

        app = server.build()
        app.add_middleware(
            CORSMiddleware,
            allow_origin_regex=r"http://.*:\d+",
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )
        app.mount("/static", StaticFiles(directory="images"), name="static")

        return app
    except Exception as e:
        logger.error(f"Failed to create app: {e}", exc_info=True)
        sys.exit(1)

async def main():
    """Main async entry point."""
    app = create_app()
    logger.info("Starting server on 0.0.0.0:10005")
    
    config = uvicorn.Config(
        app=app,
        host="0.0.0.0",
        port=10005,
        log_level="info",
        access_log=True,
        loop="asyncio"
    )
    server = uvicorn.Server(config)
    
    # Handle graceful shutdown
    loop = asyncio.get_event_loop()
    
    def handle_exit():
        logger.info("Received shutdown signal")
    
    for sig in [signal.SIGTERM, signal.SIGINT]:
        loop.add_signal_handler(sig, handle_exit)
    
    try:
        await server.serve()
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)

if __name__ == "__main__":
    signal.signal(signal.SIGTERM, lambda *args: None)  # Ignore SIGTERM
    signal.signal(signal.SIGINT, lambda *args: None)   # Ignore SIGINT
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Server stopped")
