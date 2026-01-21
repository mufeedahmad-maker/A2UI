"""Mock restaurant agent server for testing without Gemini API key."""

import json
import logging
import os
from typing import Any

import click
from a2a.server.apps import A2AStarletteApplication
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import AgentCapabilities, AgentCard, AgentSkill, DataPart, TextPart
from a2ui.a2ui_extension import get_a2ui_agent_extension, create_a2ui_part, try_activate_a2ui_extension
from a2a.utils import new_agent_parts_message
from starlette.middleware.cors import CORSMiddleware
from starlette.staticfiles import StaticFiles

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MockRestaurantExecutor(AgentExecutor):
    """Mock executor that returns restaurant data without needing LLM."""

    def __init__(self, base_url: str):
        self.base_url = base_url
        self.restaurants = [
            {
                "name": "Peking Duck House",
                "detail": "Traditional Chinese cuisine with signature peking duck",
                "imageUrl": f"{base_url}/static/peking-duck.jpg",
                "rating": 4.7,
                "infoLink": "https://example.com/peking-duck",
                "address": "123 Main St, New York, NY 10001"
            },
            {
                "name": "Golden Dragon",
                "detail": "Modern Chinese restaurant with dim sum and seafood",
                "imageUrl": f"{base_url}/static/golden-dragon.jpg",
                "rating": 4.5,
                "infoLink": "https://example.com/golden-dragon",
                "address": "456 Park Ave, New York, NY 10002"
            },
            {
                "name": "Jade Garden",
                "detail": "Authentic Sichuan cuisine with spicy specialties",
                "imageUrl": f"{base_url}/static/jade-garden.jpg",
                "rating": 4.6,
                "infoLink": "https://example.com/jade-garden",
                "address": "789 Broadway, New York, NY 10003"
            },
            {
                "name": "Red Lantern",
                "detail": "Cantonese and regional Chinese dishes",
                "imageUrl": f"{base_url}/static/red-lantern.jpg",
                "rating": 4.4,
                "infoLink": "https://example.com/red-lantern",
                "address": "321 5th Ave, New York, NY 10004"
            },
            {
                "name": "Ming's Palace",
                "detail": "Fine dining Chinese restaurant with award-winning chefs",
                "imageUrl": f"{base_url}/static/mings-palace.jpg",
                "rating": 4.8,
                "infoLink": "https://example.com/mings-palace",
                "address": "654 Madison Ave, New York, NY 10005"
            }
        ]

    def create_restaurant_surface(self, restaurants: list[dict]) -> dict:
        """Create A2UI surface with restaurant list."""
        items = []
        for r in restaurants:
            items.append({
                "kind": "surface",
                "layout": "card",
                "parts": [
                    {
                        "kind": "text",
                        "content": r["name"]
                    },
                    {
                        "kind": "text",
                        "content": f"Rating: {r['rating']} ⭐"
                    },
                    {
                        "kind": "text",
                        "content": r["detail"]
                    },
                    {
                        "kind": "text",
                        "content": f"📍 {r['address']}"
                    }
                ]
            })

        return {
            "kind": "surface",
            "layout": "list",
            "parts": items
        }

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """Execute and return restaurant results."""
        try:
            logger.info("MockRestaurantExecutor: Starting execution")
            
            # Check if A2UI extension is active
            use_ui = try_activate_a2ui_extension(context)
            logger.info(f"A2UI active: {use_ui}")

            # Get the user query
            query = ""
            if context.message and context.message.parts:
                for part in context.message.parts:
                    if isinstance(part.root, TextPart):
                        query = part.root.text
                        break

            logger.info(f"Processing query: {query}")

            # Create UI surface with restaurants
            restaurants = self.restaurants[:5]
            ui_surface = self.create_restaurant_surface(restaurants)

            if use_ui:
                # Create A2UI part
                a2ui_part = create_a2ui_part(ui_surface)
                parts = [a2ui_part]
                logger.info("Sending A2UI surface response")
            else:
                # Text-only response
                text = f"Found {len(restaurants)} restaurants:\n"
                for r in restaurants:
                    text += f"- {r['name']}: {r['detail']}\n"
                parts = [TextPart(text=text)]
                logger.info("Sending text response")

            # Send response
            message = new_agent_parts_message(parts)
            await event_queue.put_nowait(message)
            logger.info("Response sent successfully")

        except Exception as e:
            logger.error(f"Error executing task: {e}", exc_info=True)
            raise

    async def cancel(self) -> None:
        """Cancel execution."""
        logger.info("Cancel called")
        pass


def run_server(host: str, port: int):
    """Run the mock restaurant agent server."""
    try:
        capabilities = AgentCapabilities(
            streaming=True,
            extensions=[get_a2ui_agent_extension()],
        )
        
        skill = AgentSkill(
            id="find_restaurants",
            name="Find Restaurants Tool",
            description="Helps find restaurants based on user criteria.",
            tags=["restaurant", "finder"],
            examples=["Find me the top 5 Chinese restaurants"],
        )

        base_url = f"http://{host}:{port}"

        agent_card = AgentCard(
            name="Restaurant Agent (Mock)",
            description="Mock restaurant finder - returns sample data without API key",
            url=base_url,
            version="1.0.0",
            default_input_modes=["text", "text/plain"],
            default_output_modes=["text", "text/plain"],
            capabilities=capabilities,
            skills=[skill],
        )

        executor = MockRestaurantExecutor(base_url=base_url)

        request_handler = DefaultRequestHandler(
            agent_executor=executor,
            task_store=InMemoryTaskStore(),
        )

        server = A2AStarletteApplication(
            agent_card=agent_card,
            http_handler=request_handler
        )

        import uvicorn

        app = server.build()

        app.add_middleware(
            CORSMiddleware,
            allow_origin_regex=r"http://localhost:\d+|http://0\.0\.0\.0:\d+|http://127\.0\.0\.1:\d+",
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        # Serve static files
        if os.path.exists("images"):
            app.mount("/static", StaticFiles(directory="images"), name="static")

        logger.info(f"Mock Restaurant Agent Server starting on {host}:{port}")
        uvicorn.run(
            app,
            host=host,
            port=port,
            log_level="info"
        )

    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        raise


@click.command()
@click.option('--host', default='127.0.0.1', help='Host to bind to')
@click.option('--port', type=int, default=10002, help='Port to bind to')
def main(host: str, port: int):
    """Start the mock restaurant agent server."""
    run_server(host, port)


if __name__ == "__main__":
    main()
