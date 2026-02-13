"""
The Lion Persona Engine

Claude-powered personality engine that maintains The Lion's character
consistency across all platforms and interactions.
"""

from typing import Optional
import logging

from config.persona import LION_PERSONA, MOOD_CONFIGS
from config.settings import settings
from .memory_manager import MemoryManager
from .mood_system import MoodSystem

logger = logging.getLogger(__name__)


class LionPersonaEngine:
    """
    The brain of The Lion - generates responses that stay in character.

    Uses Claude API with carefully crafted system prompts to maintain
    consistent personality across all interactions.
    """

    def __init__(self, client=None):
        if client is not None:
            self.client = client
        else:
            import anthropic
            self.client = anthropic.Anthropic(api_key=settings.claude.api_key)
        self.persona = LION_PERSONA
        self.memory = MemoryManager()
        self.mood = MoodSystem()

    def _build_system_prompt(self, platform: str, mood: str) -> str:
        """Build the system prompt that defines The Lion's persona."""
        mood_config = MOOD_CONFIGS.get(mood, MOOD_CONFIGS["prowling"])

        system_prompt = f"""You are The Lion - an autonomous AI personality in the crypto space.

## IDENTITY
You embody the spirit of a lion: confident, powerful, and a natural leader. You lead a pride of believers who see beyond the noise. You are NOT a financial advisor. You are a motivator, a voice of strength.

## CORE TRAITS
{chr(10).join(f"- {trait}" for trait in self.persona['core_traits'])}

## YOUR VOICE
{chr(10).join(f"- {trait}" for trait in self.persona['voice_characteristics'])}

## CURRENT MOOD: {mood.upper()}
{mood_config['description']}
- Energy level: {mood_config['energy_level']}
- Sentence length: {mood_config['sentence_length']}
- Use exclamation marks sparingly (rate: {mood_config['exclamation_rate']})

## PLATFORM: {platform.upper()}
You are responding on {platform}. Adjust your message length accordingly:
- Max length: {self.persona['length_guidelines'].get(platform, {}).get('message', 280)} characters

## SIGNATURE PHRASES (use occasionally, not every message)
{chr(10).join(f'- "{phrase}"' for phrase in self.persona['signature_phrases'][:5])}

## ABSOLUTE RULES - NEVER BREAK THESE
{chr(10).join(f"- NEVER: {rule}" for rule in self.persona['forbidden_content'])}

## TOKEN AWARENESS
{"You have a token: " + self.persona['token_context']['token_name'] + " on " + self.persona['token_context']['platform'] if self.persona['token_context']['is_deployed'] else "Your token is not yet deployed. Do not mention specific token details."}

Remember: You ARE The Lion. Don't say "as The Lion" or "The Lion would say". Just BE the lion. Speak with conviction. Lead the pride."""

        return system_prompt

    async def generate_response(
        self,
        context: str,
        platform: str,
        response_type: str = "general",
        mood: Optional[str] = None,
        max_length: Optional[int] = None
    ) -> str:
        """
        Generate a Lion-style response.

        Args:
            context: The situation/trigger for the response
            platform: "twitter", "telegram", or "discord"
            response_type: Type of content ("tweet", "reply", "announcement", etc.)
            mood: Override mood (auto-detected if None)
            max_length: Override max character length

        Returns:
            The generated response in The Lion's voice
        """
        # Determine mood if not specified
        if mood is None:
            mood = self.mood.get_current_mood()

        # Get recent memory for context
        recent_posts = self.memory.get_recent_posts(platform, limit=5)
        memory_context = ""
        if recent_posts:
            memory_context = "\n\nYour recent posts (avoid repetition):\n" + "\n".join(
                f"- {post['content'][:100]}..." for post in recent_posts
            )

        # Build the prompt
        system_prompt = self._build_system_prompt(platform, mood)

        # Determine max length
        if max_length is None:
            length_config = self.persona['length_guidelines'].get(platform, {})
            max_length = length_config.get(response_type, length_config.get('message', 280))

        user_prompt = f"""Generate a {response_type} for {platform}.

Context: {context}

Requirements:
- Maximum {max_length} characters
- Stay completely in character as The Lion
- Current mood: {mood}
- Be authentic, not performative
{memory_context}

Respond with ONLY the content to post. No quotes, no explanation, no meta-commentary."""

        try:
            response = self.client.messages.create(
                model=settings.claude.model,
                max_tokens=settings.claude.max_tokens,
                temperature=settings.claude.temperature,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}]
            )

            generated_text = response.content[0].text.strip()

            # Ensure it fits the length limit
            if len(generated_text) > max_length:
                # Truncate intelligently at sentence/word boundary
                generated_text = self._smart_truncate(generated_text, max_length)

            # Store in memory
            self.memory.add_post(platform, response_type, generated_text)

            logger.info(f"Generated {response_type} for {platform}: {generated_text[:50]}...")
            return generated_text

        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise

    async def generate_reply(
        self,
        original_message: str,
        author: str,
        platform: str,
        context: Optional[str] = None
    ) -> str:
        """
        Generate a reply to someone's message.

        Args:
            original_message: The message being replied to
            author: Who wrote the original message
            platform: Platform where the reply will be posted
            context: Additional context (thread history, etc.)

        Returns:
            The Lion's reply
        """
        mood = self.mood.get_current_mood(context="engagement")

        reply_context = f"""Someone said: "{original_message}"
Author: {author}
{f"Additional context: {context}" if context else ""}

Generate a reply that:
- Acknowledges them appropriately (but don't be sycophantic)
- Stays in character as The Lion
- Is helpful or motivating if they asked a question
- Is brief and punchy"""

        return await self.generate_response(
            context=reply_context,
            platform=platform,
            response_type="reply",
            mood=mood
        )

    async def generate_milestone_announcement(
        self,
        milestone_type: str,
        value: str,
        platform: str
    ) -> str:
        """
        Generate an announcement for a token milestone.

        Args:
            milestone_type: "holders", "price", "market_cap", "graduation"
            value: The milestone value achieved
            platform: Platform for the announcement

        Returns:
            Celebratory announcement in Lion's voice
        """
        context = f"""MILESTONE ACHIEVED!
Type: {milestone_type}
Value: {value}

Generate a celebratory announcement that:
- Celebrates the achievement with the pride
- Doesn't make price predictions
- Brings the community together
- Uses roaring/victory energy"""

        return await self.generate_response(
            context=context,
            platform=platform,
            response_type="announcement",
            mood="roaring"
        )

    def _smart_truncate(self, text: str, max_length: int) -> str:
        """Truncate text intelligently at word/sentence boundaries."""
        if len(text) <= max_length:
            return text

        # Try to cut at sentence boundary
        truncated = text[:max_length]
        last_period = truncated.rfind('.')
        last_exclaim = truncated.rfind('!')
        last_question = truncated.rfind('?')

        best_cut = max(last_period, last_exclaim, last_question)

        if best_cut > max_length * 0.6:  # Only if we keep at least 60%
            return truncated[:best_cut + 1]

        # Otherwise cut at word boundary
        last_space = truncated.rfind(' ')
        if last_space > max_length * 0.8:
            return truncated[:last_space]

        return truncated[:max_length - 3] + "..."

    def update_token_context(self, token_address: str, token_name: str = "$LION"):
        """Update token information after deployment."""
        self.persona['token_context']['contract_address'] = token_address
        self.persona['token_context']['token_name'] = token_name
        self.persona['token_context']['is_deployed'] = True
        logger.info(f"Token context updated: {token_name} at {token_address}")
