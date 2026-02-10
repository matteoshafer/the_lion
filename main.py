"""
The Lion - Autonomous AI Influencer Agent

Entry point for running The Lion.
"""

import asyncio
import logging
import signal
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv
from orchestration.scheduler import LionOrchestrator

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('lion.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


async def main():
    """Main entry point."""
    # Load environment variables
    load_dotenv()

    print("""
    ╔══════════════════════════════════════════╗
    ║                                          ║
    ║              THE LION                    ║
    ║                                          ║
    ║      Autonomous AI Influencer Agent      ║
    ║                                          ║
    ║      "The pride moves as one."           ║
    ║                                          ║
    ╚══════════════════════════════════════════╝
    """)

    # Initialize orchestrator
    orchestrator = LionOrchestrator()

    # Handle shutdown signals
    loop = asyncio.get_event_loop()

    def shutdown_handler():
        logger.info("Shutdown signal received")
        asyncio.create_task(orchestrator.shutdown())

    # Register signal handlers (Unix)
    try:
        loop.add_signal_handler(signal.SIGINT, shutdown_handler)
        loop.add_signal_handler(signal.SIGTERM, shutdown_handler)
    except NotImplementedError:
        # Windows doesn't support add_signal_handler
        pass

    try:
        # Start The Lion
        await orchestrator.start()

        # Keep running
        logger.info("The Lion is running. Press Ctrl+C to stop.")

        while orchestrator.running:
            await asyncio.sleep(1)

    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        await orchestrator.shutdown()


def run():
    """Synchronous entry point."""
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    run()
