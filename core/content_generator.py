"""
Content Generator for The Lion

High-level content generation that combines persona, mood, and context
to produce various types of content.
"""

from typing import Optional
import logging
import random

from .persona_engine import LionPersonaEngine
from .mood_system import MoodSystem
from config.persona import LION_PERSONA

logger = logging.getLogger(__name__)


class ContentGenerator:
    """
    Generates various types of content for The Lion.

    Content types:
    - Scheduled tweets (motivation, market obs, wisdom)
    - Replies to mentions
    - Milestone announcements
    - Community messages
    """

    def __init__(self, persona_engine: LionPersonaEngine):
        self.persona = persona_engine
        self.mood = MoodSystem()

    async def generate_scheduled_tweet(self, content_type: str) -> str:
        """
        Generate a scheduled tweet based on content type.

        Content types:
        - motivation: Inspiring, uplifting content
        - market_observation: Commentary on market conditions
        - wisdom: Thoughtful, philosophical content
        - community: Pride-building, community-focused
        """
        prompts = {
            "motivation": self._get_motivation_prompt(),
            "market_observation": self._get_market_observation_prompt(),
            "wisdom": self._get_wisdom_prompt(),
            "community": self._get_community_prompt()
        }

        context = prompts.get(content_type, prompts["motivation"])

        return await self.persona.generate_response(
            context=context,
            platform="twitter",
            response_type="tweet"
        )

    def _get_motivation_prompt(self) -> str:
        """Get a randomized motivation prompt."""
        themes = [
            "Share a thought about strength and perseverance",
            "Inspire the pride about patience and long-term thinking",
            "Motivate holders during market uncertainty",
            "Celebrate the lion mindset and independent thinking",
            "Encourage the community to stay focused on their goals",
            "Share wisdom about not following the herd",
            "Inspire confidence without making promises"
        ]
        return random.choice(themes)

    def _get_market_observation_prompt(self) -> str:
        """Get a market observation prompt."""
        themes = [
            "Comment on general market sentiment (no price predictions)",
            "Share an observation about crypto market behavior",
            "Note something interesting happening in the space",
            "Comment on market patience and timing",
            "Observe the difference between smart money and panic"
        ]
        return random.choice(themes)

    def _get_wisdom_prompt(self) -> str:
        """Get a wisdom/philosophical prompt."""
        themes = [
            "Share a piece of trading or investing wisdom",
            "Reflect on what separates lions from sheep in the market",
            "Offer perspective on short-term vs long-term thinking",
            "Share a thought about community and the pride",
            "Reflect on lessons learned from market cycles"
        ]
        return random.choice(themes)

    def _get_community_prompt(self) -> str:
        """Get a community-building prompt."""
        themes = [
            "Acknowledge and appreciate the pride",
            "Build excitement about the community's growth",
            "Celebrate the strength of diamond hands",
            "Welcome newcomers to the pride",
            "Highlight what makes this community special"
        ]
        return random.choice(themes)

    async def generate_reply(
        self,
        original_message: str,
        author: str,
        platform: str,
        is_question: bool = False
    ) -> str:
        """
        Generate a reply to someone's message.

        Args:
            original_message: What they said
            author: Who said it
            platform: Where to reply
            is_question: Whether they asked a question
        """
        if is_question:
            context = f"""Responding to a question from {author}: "{original_message}"
Be helpful but stay in character. Never give financial advice."""
        else:
            context = f"""Responding to {author} who said: "{original_message}"
Engage authentically. Brief but meaningful."""

        return await self.persona.generate_reply(
            original_message=original_message,
            author=author,
            platform=platform,
            context=context
        )

    async def generate_milestone_post(
        self,
        milestone_type: str,
        value: str,
        platform: str
    ) -> str:
        """
        Generate a celebration post for a milestone.

        Args:
            milestone_type: What milestone (holders, price_multiple, market_cap)
            value: The value achieved
            platform: Where to post
        """
        return await self.persona.generate_milestone_announcement(
            milestone_type=milestone_type,
            value=value,
            platform=platform
        )

    async def generate_gm_tweet(self) -> str:
        """Generate a morning tweet."""
        themes = [
            "Start the day with lion energy",
            "Morning motivation for the pride",
            "New day, new opportunities",
            "The pride wakes hungry"
        ]

        return await self.persona.generate_response(
            context=random.choice(themes),
            platform="twitter",
            response_type="tweet",
            mood="roaring"
        )

    async def generate_gn_tweet(self) -> str:
        """Generate a night tweet."""
        themes = [
            "Evening reflection for the pride",
            "Rest well, hunt tomorrow",
            "Wisdom for the night owls",
            "Patience through the night"
        ]

        return await self.persona.generate_response(
            context=random.choice(themes),
            platform="twitter",
            response_type="tweet",
            mood="resting"
        )

    async def generate_token_update(
        self,
        metrics: dict,
        platform: str
    ) -> Optional[str]:
        """
        Generate a token update if metrics are noteworthy.

        Args:
            metrics: Current token metrics
            platform: Where to post

        Returns:
            Update content or None if not noteworthy
        """
        # Only post updates for significant changes
        change = metrics.get("change_24h", 0)
        holders = metrics.get("holders", 0)
        prev_holders = metrics.get("prev_holders", 0)

        # Check for noteworthy changes
        if abs(change) < 10 and (holders - prev_holders) < 50:
            return None  # Not noteworthy

        context = f"""Token update:
- 24h change: {change}%
- Current holders: {holders}
- New holders: {holders - prev_holders}

Share an update that celebrates progress without making predictions."""

        return await self.persona.generate_response(
            context=context,
            platform=platform,
            response_type="announcement",
            mood="roaring" if change > 0 else "prowling"
        )
