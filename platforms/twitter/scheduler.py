"""
Twitter Scheduler for The Lion

Manages scheduled posting with natural variation.
"""

import random
from datetime import datetime
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from .client import LionTwitterClient
from core.content_generator import ContentGenerator
from config.schedules import SCHEDULE_CONFIG

logger = logging.getLogger(__name__)


class TwitterScheduler:
    """
    Manages scheduled Twitter posting.

    Features:
    - Time-based scheduled posts
    - Jitter for natural timing variation
    - Content type rotation
    - Rate limit awareness
    """

    def __init__(
        self,
        client: LionTwitterClient,
        content_generator: ContentGenerator,
        scheduler: AsyncIOScheduler
    ):
        self.client = client
        self.content = content_generator
        self.scheduler = scheduler
        self.config = SCHEDULE_CONFIG["twitter"]

    def setup_scheduled_jobs(self):
        """Configure all scheduled posting jobs."""
        for post_config in self.config["scheduled_posts"]:
            # Calculate jitter in seconds
            jitter = post_config.get("jitter_minutes", 15) * 60

            self.scheduler.add_job(
                self._post_scheduled_content,
                CronTrigger(
                    hour=post_config["hour"],
                    minute=post_config["minute"],
                    jitter=jitter
                ),
                id=f"twitter_{post_config['name']}",
                kwargs={
                    "content_type": post_config["content_type"],
                    "mood": post_config.get("mood")
                },
                replace_existing=True
            )

            logger.info(
                f"Scheduled {post_config['name']} at {post_config['hour']}:{post_config['minute']:02d} "
                f"(+/- {post_config.get('jitter_minutes', 15)} min)"
            )

    async def _post_scheduled_content(self, content_type: str, mood: str = None):
        """Generate and post scheduled content."""
        try:
            # Generate content
            tweet = await self.content.generate_scheduled_tweet(content_type)

            if not tweet:
                logger.warning(f"Failed to generate {content_type} tweet")
                return

            # Post it
            result = await self.client.post_tweet(tweet)

            if result:
                logger.info(f"Posted scheduled {content_type}: {tweet[:50]}...")
            else:
                logger.error(f"Failed to post scheduled {content_type}")

        except Exception as e:
            logger.error(f"Error in scheduled post: {e}")

    async def post_milestone(self, milestone_type: str, value: str):
        """Post a milestone celebration tweet."""
        try:
            tweet = await self.content.generate_milestone_post(
                milestone_type=milestone_type,
                value=value,
                platform="twitter"
            )

            if tweet:
                result = await self.client.post_tweet(tweet)
                if result:
                    logger.info(f"Posted milestone tweet: {milestone_type} = {value}")
                    return result

        except Exception as e:
            logger.error(f"Error posting milestone: {e}")

        return None

    async def post_now(self, content_type: str = "motivation") -> bool:
        """
        Post content immediately (for manual triggers).

        Returns:
            True if posted successfully
        """
        try:
            tweet = await self.content.generate_scheduled_tweet(content_type)
            if tweet:
                result = await self.client.post_tweet(tweet)
                return result is not None
        except Exception as e:
            logger.error(f"Error posting immediately: {e}")

        return False
