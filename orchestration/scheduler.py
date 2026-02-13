"""
Central Orchestrator for The Lion

Coordinates all platform activities, scheduling, and cross-platform operations.
"""

import asyncio
import logging
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from config.settings import settings
from config.schedules import SCHEDULE_CONFIG
from core.persona_engine import LionPersonaEngine
from core.content_generator import ContentGenerator
from core.memory_manager import MemoryManager

logger = logging.getLogger(__name__)


class LionOrchestrator:
    """
    Central orchestrator for The Lion.

    Manages:
    - All platform clients and bots
    - Scheduled tasks
    - Cross-platform announcements
    - Global state
    """

    def __init__(self, demo_mode=False):
        self.demo_mode = demo_mode
        self.scheduler = AsyncIOScheduler()

        # Core components
        self.memory = MemoryManager()

        if demo_mode:
            from core.demo_mode import MockAnthropicClient
            self.persona = LionPersonaEngine(client=MockAnthropicClient())
            logger.info("[DEMO] Persona Engine initialized (mock AI)")
        else:
            self.persona = LionPersonaEngine()

        self.content = ContentGenerator(self.persona)

        # Platform clients (initialized lazily)
        self.twitter_client = None
        self.twitter_scheduler = None
        self.mention_monitor = None
        self.telegram_bot = None
        self.discord_bot = None

        # State
        self.running = False

    async def start(self):
        """Start all services."""
        logger.info("Starting The Lion...")

        # Validate settings
        issues = settings.validate()
        if issues:
            logger.warning(f"Configuration issues: {issues}")
            # Continue anyway - some platforms may work

        # Initialize platforms
        await self._init_platforms()

        # Setup scheduled jobs
        self._setup_scheduled_jobs()

        # Start the scheduler
        self.scheduler.start()
        self.running = True

        logger.info("The Lion is awake and prowling.")

    async def _init_platforms(self):
        """Initialize all platform clients."""
        if self.demo_mode:
            from core.demo_mode import MockTwitterClient, MockTelegramBot, MockDiscordBot
            self.twitter_client = MockTwitterClient()
            self.twitter_scheduler = None  # Demo uses direct posting, not scheduled jobs
            self.telegram_bot = MockTelegramBot(self.content, self.memory)
            self.discord_bot = MockDiscordBot(self.content, self.memory)
            logger.info("[DEMO] All platform clients initialized (simulated)")
            return

        # Lazy imports for platform clients (require external packages)
        from platforms.twitter.client import LionTwitterClient
        from platforms.twitter.scheduler import TwitterScheduler
        from platforms.twitter.monitor import MentionMonitor
        from platforms.telegram.bot import LionTelegramBot
        from platforms.discord.bot import LionDiscordBot

        # Twitter
        if settings.twitter.api_key:
            try:
                self.twitter_client = LionTwitterClient()
                self.twitter_scheduler = TwitterScheduler(
                    self.twitter_client,
                    self.content,
                    self.scheduler
                )
                self.mention_monitor = MentionMonitor(
                    self.twitter_client,
                    self.content,
                    self.memory
                )
                self.twitter_scheduler.setup_scheduled_jobs()
                logger.info("Twitter initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Twitter: {e}")

        # Telegram
        if settings.telegram.bot_token:
            try:
                self.telegram_bot = LionTelegramBot(self.content, self.memory)
                await self.telegram_bot.start_async()
                logger.info("Telegram initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Telegram: {e}")

        # Discord
        if settings.discord.bot_token:
            try:
                self.discord_bot = LionDiscordBot(self.content, self.memory)
                # Discord runs in background task
                asyncio.create_task(self._run_discord())
                logger.info("Discord initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Discord: {e}")

    async def _run_discord(self):
        """Run Discord bot in background."""
        try:
            await self.discord_bot.start(settings.discord.bot_token)
        except Exception as e:
            logger.error(f"Discord error: {e}")

    def _setup_scheduled_jobs(self):
        """Setup global scheduled jobs."""
        # Twitter mention monitoring
        if self.mention_monitor:
            self.scheduler.add_job(
                self.mention_monitor.poll_mentions,
                IntervalTrigger(
                    minutes=SCHEDULE_CONFIG["twitter"]["mention_check_interval_minutes"]
                ),
                id="twitter_mention_monitor",
                replace_existing=True
            )
            logger.info("Twitter mention monitor scheduled")

        # Memory cleanup (daily)
        self.scheduler.add_job(
            self._cleanup_memory,
            IntervalTrigger(hours=24),
            id="memory_cleanup",
            replace_existing=True
        )

    async def _cleanup_memory(self):
        """Clean up old memory data."""
        deleted = self.memory.cleanup_old_data(days=30)
        logger.info(f"Memory cleanup: removed {deleted} old records")

    async def broadcast_announcement(self, message: str):
        """
        Broadcast an announcement to all platforms.

        Used for milestones and important updates.
        """
        delay = 1 if self.demo_mode else SCHEDULE_CONFIG.get("cross_post_delay_seconds", 30)

        # Twitter
        if self.twitter_client:
            try:
                await self.twitter_client.post_tweet(message[:280])
                logger.info("Broadcast to Twitter")
            except Exception as e:
                logger.error(f"Twitter broadcast failed: {e}")

        await asyncio.sleep(delay)

        # Telegram
        if self.telegram_bot:
            try:
                await self.telegram_bot.send_announcement(message)
                logger.info("Broadcast to Telegram")
            except Exception as e:
                logger.error(f"Telegram broadcast failed: {e}")

        await asyncio.sleep(delay)

        # Discord
        if self.discord_bot:
            try:
                await self.discord_bot.send_announcement(message, embed=True)
                logger.info("Broadcast to Discord")
            except Exception as e:
                logger.error(f"Discord broadcast failed: {e}")

    async def announce_milestone(self, milestone_type: str, value: str):
        """Announce a milestone across all platforms."""
        # Generate platform-specific announcements
        platforms = []

        if self.twitter_client and self.twitter_scheduler:
            platforms.append(("twitter", self.twitter_scheduler.post_milestone))
        elif self.twitter_client:
            async def twitter_milestone(mt, v):
                msg = await self.content.generate_milestone_post(mt, v, "twitter")
                await self.twitter_client.post_tweet(msg)
            platforms.append(("twitter", twitter_milestone))

        if self.telegram_bot:
            async def telegram_milestone(mt, v):
                msg = await self.content.generate_milestone_post(mt, v, "telegram")
                await self.telegram_bot.send_announcement(msg)
            platforms.append(("telegram", telegram_milestone))

        if self.discord_bot:
            platforms.append(("discord", self.discord_bot.send_milestone_announcement))

        delay = 1 if self.demo_mode else SCHEDULE_CONFIG.get("cross_post_delay_seconds", 30)

        for platform_name, post_func in platforms:
            try:
                await post_func(milestone_type, value)
                logger.info(f"Milestone announced on {platform_name}")
                await asyncio.sleep(delay)
            except Exception as e:
                logger.error(f"Milestone announcement failed on {platform_name}: {e}")

    async def shutdown(self):
        """Gracefully shutdown all services."""
        logger.info("Shutting down The Lion...")
        self.running = False

        # Stop scheduler
        self.scheduler.shutdown()

        # Stop Telegram
        if self.telegram_bot:
            await self.telegram_bot.stop_async()

        # Stop Discord
        if self.discord_bot:
            await self.discord_bot.close()

        logger.info("The Lion rests.")

    async def post_now(self, platform: str = "twitter", content_type: str = "motivation"):
        """Manually trigger a post (useful for testing)."""
        if platform == "twitter" and self.twitter_scheduler:
            return await self.twitter_scheduler.post_now(content_type)

        return False
