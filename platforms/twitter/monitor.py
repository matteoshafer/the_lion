"""
Mention Monitor for The Lion

Monitors Twitter mentions and generates appropriate responses.
"""

import random
from datetime import datetime, timedelta
import logging

from .client import LionTwitterClient
from core.content_generator import ContentGenerator
from core.memory_manager import MemoryManager

logger = logging.getLogger(__name__)


class MentionMonitor:
    """
    Monitors and responds to Twitter mentions.

    Strategy:
    - Poll mentions every few minutes
    - Respond to meaningful mentions (not spam)
    - Rate limit responses to avoid spam flags
    - Track conversation threads
    """

    def __init__(
        self,
        client: LionTwitterClient,
        content_generator: ContentGenerator,
        memory: MemoryManager
    ):
        self.client = client
        self.content = content_generator
        self.memory = memory

        self.last_mention_id = None
        self.response_cooldown = {}  # user_id: last_response_time
        self.cooldown_minutes = 30  # Don't respond to same user within 30 min

    async def poll_mentions(self):
        """
        Main polling function - called by scheduler.

        Fetches new mentions and responds appropriately.
        """
        try:
            mentions = await self.client.get_mentions(since_id=self.last_mention_id)

            if not mentions:
                return

            # Update last mention ID
            self.last_mention_id = mentions[0]["id"]

            for mention in mentions:
                await self._process_mention(mention)

        except Exception as e:
            logger.error(f"Error polling mentions: {e}")

    async def _process_mention(self, mention: dict):
        """Process a single mention and decide whether to respond."""
        user_id = mention["author_id"]
        username = mention.get("author_username", "friend")
        text = mention["text"]
        tweet_id = mention["id"]

        # Check if we should respond
        if not self._should_respond(user_id, text):
            logger.debug(f"Skipping mention from {username}: {text[:50]}")
            return

        # Generate response
        try:
            # Check if it's a question
            is_question = "?" in text

            response = await self.content.generate_reply(
                original_message=text,
                author=username,
                platform="twitter",
                is_question=is_question
            )

            if response:
                # Post the reply
                result = await self.client.reply_to_tweet(tweet_id, response)

                if result:
                    # Record interaction
                    self.memory.record_interaction("twitter", user_id, "reply")
                    self.response_cooldown[user_id] = datetime.now()

                    # Store conversation
                    self.memory.add_conversation(
                        platform="twitter",
                        thread_id=mention.get("conversation_id", tweet_id),
                        user_id=user_id,
                        user_message=text,
                        lion_response=response
                    )

                    logger.info(f"Replied to {username}: {response[:50]}...")

        except Exception as e:
            logger.error(f"Error responding to mention: {e}")

    def _should_respond(self, user_id: str, text: str) -> bool:
        """
        Decide if we should respond to this mention.

        Factors:
        - User not in cooldown
        - Not spam/bot patterns
        - Has meaningful content
        - Random skip for naturalness
        """
        # Check cooldown
        if user_id in self.response_cooldown:
            last_response = self.response_cooldown[user_id]
            if datetime.now() - last_response < timedelta(minutes=self.cooldown_minutes):
                return False

        # Skip spam patterns
        spam_patterns = [
            "airdrop",
            "free crypto",
            "dm me",
            "check bio",
            "whitelist",
            "giveaway"
        ]
        text_lower = text.lower()
        if any(pattern in text_lower for pattern in spam_patterns):
            return False

        # Skip very short mentions (just @)
        # Remove the @mention part and check remaining content
        words = text.split()
        non_mention_words = [w for w in words if not w.startswith("@")]
        if len(non_mention_words) < 2:
            return False

        # Random skip (30% chance to skip) for naturalness
        if random.random() < 0.3:
            return False

        return True

    def reset_cooldown(self, user_id: str):
        """Reset cooldown for a specific user."""
        if user_id in self.response_cooldown:
            del self.response_cooldown[user_id]
