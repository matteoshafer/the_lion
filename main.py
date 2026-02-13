"""
The Lion - Autonomous AI Influencer Agent

Entry point for running The Lion.
"""

import argparse
import asyncio
import logging
import signal
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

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


BANNER = """
    +==========================================+
    |                                          |
    |              THE LION                    |
    |                                          |
    |      Autonomous AI Influencer Agent      |
    |                                          |
    |      "The pride moves as one."           |
    |                                          |
    +==========================================+
"""

DEMO_BANNER = """
    +==========================================+
    |                                          |
    |         THE LION  [DEMO MODE]            |
    |                                          |
    |      Autonomous AI Influencer Agent      |
    |                                          |
    |    No API keys needed - simulated run    |
    |                                          |
    +==========================================+
"""


async def run_demo():
    """Run The Lion in demo mode - no API keys required."""
    from core.demo_mode import run_demo_sequence

    print(DEMO_BANNER)

    orchestrator = LionOrchestrator(demo_mode=True)

    try:
        await orchestrator.start()
        await run_demo_sequence(orchestrator)
    except Exception as e:
        logger.error(f"Demo error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await orchestrator.shutdown()


async def main():
    """Main entry point for normal operation."""
    from dotenv import load_dotenv
    load_dotenv()

    print(BANNER)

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
    parser = argparse.ArgumentParser(description="The Lion - Autonomous AI Influencer Agent")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run in demo mode (no API keys needed, simulates all services)"
    )
    args = parser.parse_args()

    try:
        if args.demo:
            asyncio.run(run_demo())
        else:
            asyncio.run(main())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    run()
