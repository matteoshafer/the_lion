"""
Mood System for The Lion

Adds natural variation to The Lion's personality by adjusting mood
based on time of day, market conditions, and random variation.
"""

import random
from datetime import datetime
from typing import Optional
import logging

from config.persona import MOOD_CONFIGS

logger = logging.getLogger(__name__)


class MoodSystem:
    """
    Manages The Lion's mood state for natural variation.

    Moods affect:
    - Energy level in responses
    - Sentence length and structure
    - Emoji/exclamation usage
    - Overall tone
    """

    def __init__(self):
        self.current_mood = "prowling"
        self.mood_override = None
        self.mood_override_until = None

    def get_current_mood(
        self,
        context: Optional[str] = None,
        market_data: Optional[dict] = None
    ) -> str:
        """
        Determine the current mood based on various factors.

        Args:
            context: Situation context (e.g., "milestone", "engagement")
            market_data: Token metrics if available

        Returns:
            Mood name: "roaring", "prowling", "resting", or "hunting"
        """
        # Check for active override
        if self.mood_override and self.mood_override_until:
            if datetime.now() < self.mood_override_until:
                return self.mood_override
            else:
                self.mood_override = None
                self.mood_override_until = None

        # Context-driven mood
        if context:
            for mood_name, config in MOOD_CONFIGS.items():
                if any(trigger in context.lower() for trigger in config.get("triggers", [])):
                    return mood_name

        # Market-driven mood
        if market_data:
            return self._mood_from_market(market_data)

        # Time-based mood
        return self._mood_from_time()

    def _mood_from_time(self) -> str:
        """Determine mood based on time of day."""
        hour = datetime.now().hour

        # Night time (10 PM - 6 AM): resting
        if hour >= 22 or hour < 6:
            return "resting"

        # Morning (6 AM - 10 AM): roaring (start the day strong)
        if 6 <= hour < 10:
            return "roaring"

        # Market hours (10 AM - 4 PM): prowling (watching, analyzing)
        if 10 <= hour < 16:
            return "prowling"

        # Evening (4 PM - 10 PM): hunting (opportunities)
        return "hunting"

    def _mood_from_market(self, market_data: dict) -> str:
        """Adjust mood based on token performance."""
        change_24h = market_data.get("change_24h", 0)
        volume_spike = market_data.get("volume_spike", False)

        # Big pump: roaring
        if change_24h > 20:
            return "roaring"

        # Moderate gains or volume spike: hunting
        if change_24h > 5 or volume_spike:
            return "hunting"

        # Sideways or slight down: prowling (patient)
        if change_24h > -10:
            return "prowling"

        # Significant down: resting (wise, patient)
        return "resting"

    def set_mood_override(self, mood: str, duration_minutes: int = 30):
        """
        Temporarily override the mood.

        Useful for specific events like milestone celebrations.
        """
        if mood not in MOOD_CONFIGS:
            logger.warning(f"Invalid mood: {mood}")
            return

        from datetime import timedelta
        self.mood_override = mood
        self.mood_override_until = datetime.now() + timedelta(minutes=duration_minutes)
        logger.info(f"Mood override set to {mood} for {duration_minutes} minutes")

    def get_mood_config(self, mood: Optional[str] = None) -> dict:
        """Get the configuration for a specific mood."""
        if mood is None:
            mood = self.get_current_mood()
        return MOOD_CONFIGS.get(mood, MOOD_CONFIGS["prowling"])

    def should_use_emoji(self, mood: Optional[str] = None) -> bool:
        """Determine if The Lion should use an emoji in current mood."""
        config = self.get_mood_config(mood)
        frequency = config.get("emoji_frequency", "minimal")

        probabilities = {
            "high": 0.5,
            "moderate": 0.25,
            "minimal": 0.1,
            "none": 0.0
        }

        return random.random() < probabilities.get(frequency, 0.1)

    def should_use_exclamation(self, mood: Optional[str] = None) -> bool:
        """Determine if The Lion should use an exclamation mark."""
        config = self.get_mood_config(mood)
        rate = config.get("exclamation_rate", 0.1)
        return random.random() < rate

    def get_energy_modifier(self, mood: Optional[str] = None) -> float:
        """Get energy level (0.0-1.0) for adjusting response intensity."""
        config = self.get_mood_config(mood)
        return config.get("energy_level", 0.5)
