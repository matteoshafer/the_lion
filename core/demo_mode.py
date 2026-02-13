"""
Demo/Dry-Run Mode for The Lion

Provides mock clients that simulate all external services without API keys.
Run with: python main.py --demo
"""

import asyncio
import random
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

# ─── Pre-written Lion-style responses ───────────────────────────────────────

DEMO_TWEETS = {
    "motivation": [
        "The savanna tests those who walk it. Markets shake the weak from the strong. Stand firm. The pride doesn't run from storms - we hunt in them.",
        "Every lion was once a cub. Every holder was once a doubter. Growth isn't comfortable, but it's inevitable for those who stay.",
        "Patience isn't passive. It's the coiled spring before the strike. The pride knows when to move.",
        "They mock what they don't understand. Let them. The lion doesn't explain itself to sheep.",
        "Morning, pride. Another day to prove that conviction beats noise. Let's hunt.",
    ],
    "wisdom": [
        "The strongest in the pride aren't the loudest. They're the ones still standing when the dust settles.",
        "A lion doesn't chase every gazelle. Pick your moments. Pick your entries. Pick your battles.",
        "The savanna rewards patience and punishes panic. This has always been the way.",
        "Markets are just a mirror. They reflect fear or conviction back at you. Choose wisely what you bring.",
        "Time is the lion's ally. Those who understand this hold with unshakeable paws.",
    ],
    "market_observation": [
        "The herd scatters at every shadow. Meanwhile, the pride watches. Volatility is just the savanna breathing.",
        "Green candles bring tourists. Red candles reveal the pride. We've seen this cycle before.",
        "Volume tells the story that price tries to hide. Listen to the savanna.",
        "Another day, another test. The market doesn't care about your feelings - but the pride does.",
        "When everyone is fearful, the lion sees opportunity. When everyone is greedy, the lion rests.",
    ],
    "community": [
        "The pride grows stronger with every soul who chooses conviction over convenience.",
        "We don't build in silence - we roar together. Every holder matters. Every voice adds to the chorus.",
        "Look around you. This pride isn't built on hype. It's built on belief. That's the difference.",
        "To the ones who've been here since the beginning: the lion remembers. Always.",
        "New cubs joining the pride today? Welcome. We don't promise easy. We promise worth it.",
    ],
}

DEMO_REPLIES = [
    "The market breathes, pride. It rises, it falls. But we? We see beyond the candle. Patience is the lion's greatest weapon.",
    "Good question. The pride doesn't predict - we prepare. Stay ready, stay sharp.",
    "You already know the answer. Trust your conviction. The lion sees strength in you.",
    "Every question shows you're thinking. The herd doesn't think - they react. You're pride material.",
    "The noise fades. What remains is what matters. Hold your ground.",
]

DEMO_MILESTONES = [
    "The pride grows! {value} holders strong. Each one chose strength over doubt. Each one chose the lion's path. This is just the beginning.",
    "{value} holders! The savanna shakes with our roar. We didn't get here by following - we got here by leading. Onward, pride!",
    "Look at what conviction builds. {value} holders. Not followers. Not tourists. Believers. The lion bows to no one, but the lion honors the pride.",
]

DEMO_MENTIONS = [
    {"author": "@crypto_fan_42", "text": "@TheLionAI what do you think about the market today?"},
    {"author": "@diamond_hands_99", "text": "@TheLionAI gm king, feeling bullish today"},
    {"author": "@web3_builder", "text": "@TheLionAI any wisdom for new holders?"},
    {"author": "@moon_chaser", "text": "@TheLionAI should I be worried about this dip?"},
    {"author": "@degen_trader", "text": "@TheLionAI when are we going to the moon?"},
]


# ─── Mock Anthropic Client ─────────────────────────────────────────────────

class MockAnthropicResponse:
    """Mimics anthropic message response structure."""
    def __init__(self, text):
        self.content = [type("Block", (), {"text": text})]


class MockAnthropicMessages:
    """Mimics anthropic.Anthropic().messages interface."""
    def create(self, model=None, max_tokens=None, temperature=None, system=None, messages=None, **kwargs):
        # Parse the user prompt to determine content type
        prompt = messages[0]["content"] if messages else ""
        prompt_lower = prompt.lower()

        if "milestone" in prompt_lower or "celebration" in prompt_lower:
            text = random.choice(DEMO_MILESTONES).format(value="1,000")
        elif "reply" in prompt_lower or "someone said" in prompt_lower:
            text = random.choice(DEMO_REPLIES)
        elif "motivation" in prompt_lower or "morning" in prompt_lower:
            text = random.choice(DEMO_TWEETS["motivation"])
        elif "wisdom" in prompt_lower:
            text = random.choice(DEMO_TWEETS["wisdom"])
        elif "market" in prompt_lower:
            text = random.choice(DEMO_TWEETS["market_observation"])
        elif "community" in prompt_lower or "pride" in prompt_lower:
            text = random.choice(DEMO_TWEETS["community"])
        else:
            # Random category
            category = random.choice(list(DEMO_TWEETS.keys()))
            text = random.choice(DEMO_TWEETS[category])

        return MockAnthropicResponse(text)


class MockAnthropicClient:
    """Drop-in replacement for anthropic.Anthropic()."""
    def __init__(self, api_key=None):
        self.messages = MockAnthropicMessages()
        logger.info("[DEMO] Mock Anthropic client initialized")


# ─── Mock Twitter Client ───────────────────────────────────────────────────

class MockTwitterClient:
    """Simulates LionTwitterClient without real API calls."""

    def __init__(self):
        self._tweet_counter = 1000
        self._mention_index = 0
        self.user_id = "demo_lion_12345"
        logger.info("[DEMO] Mock Twitter client initialized")

    async def post_tweet(self, text, reply_to=None, quote_tweet_id=None):
        self._tweet_counter += 1
        tweet_id = str(self._tweet_counter)

        prefix = "  [REPLY]" if reply_to else "  [TWEET]"
        print(f"\n{prefix} {text}")

        if reply_to:
            logger.info(f"[DEMO] Reply to {reply_to}: {text[:50]}...")
        else:
            logger.info(f"[DEMO] Tweet posted: {text[:50]}...")

        return {"id": tweet_id, "text": text}

    async def get_mentions(self, since_id=None, max_results=20):
        # Return a simulated mention every other call
        if random.random() > 0.5 and self._mention_index < len(DEMO_MENTIONS):
            mention = DEMO_MENTIONS[self._mention_index]
            self._mention_index += 1
            return [{
                "id": str(2000 + self._mention_index),
                "text": mention["text"],
                "author_id": f"user_{self._mention_index}",
                "author_username": mention["author"],
            }]
        return []

    async def reply_to_tweet(self, tweet_id, text):
        return await self.post_tweet(text, reply_to=tweet_id)

    async def like_tweet(self, tweet_id):
        logger.info(f"[DEMO] Liked tweet {tweet_id}")
        return True

    async def retweet(self, tweet_id):
        logger.info(f"[DEMO] Retweeted {tweet_id}")
        return True

    async def search_tweets(self, query, max_results=10):
        return []

    async def get_tweet(self, tweet_id):
        return {"id": tweet_id, "text": "Simulated tweet content"}


# ─── Mock Telegram Bot ─────────────────────────────────────────────────────

class MockTelegramBot:
    """Simulates LionTelegramBot without real API calls."""

    def __init__(self, content_generator=None, memory=None):
        self.content = content_generator
        self.memory = memory
        logger.info("[DEMO] Mock Telegram bot initialized")

    async def start_async(self):
        logger.info("[DEMO] Telegram bot polling started (simulated)")

    async def stop_async(self):
        logger.info("[DEMO] Telegram bot stopped")

    async def send_announcement(self, message, chat_id=None):
        print(f"\n  [TELEGRAM] {message}")
        logger.info(f"[DEMO] Telegram announcement: {message[:50]}...")


# ─── Mock Discord Bot ──────────────────────────────────────────────────────

class MockDiscordBot:
    """Simulates LionDiscordBot without real API calls."""

    def __init__(self, content_generator=None, memory=None):
        self.content = content_generator
        self.memory = memory
        self.settings = type("S", (), {
            "announcements_channel": "demo-announcements",
            "general_channel": "demo-general",
            "alerts_channel": "demo-alerts",
        })
        logger.info("[DEMO] Mock Discord bot initialized")

    async def start(self, token=None):
        logger.info("[DEMO] Discord bot connected (simulated)")

    async def close(self):
        logger.info("[DEMO] Discord bot disconnected")

    async def send_announcement(self, message, channel_id=None, embed=False):
        if embed:
            print(f"\n  [DISCORD] [Embed] {message}")
        else:
            print(f"\n  [DISCORD] {message}")
        logger.info(f"[DEMO] Discord announcement: {message[:50]}...")

    async def send_milestone_announcement(self, milestone_type, value):
        text = random.choice(DEMO_MILESTONES).format(value=value)
        await self.send_announcement(text, embed=True)


# ─── Demo Sequence Runner ──────────────────────────────────────────────────

async def run_demo_sequence(orchestrator):
    """
    Run a scripted demo showing all of The Lion's capabilities.
    """
    print("\n" + "=" * 55)
    print("  DEMO SEQUENCE - Showing The Lion's capabilities")
    print("=" * 55)

    await asyncio.sleep(1)

    # 1. Scheduled Tweet - Motivation
    print("\n--- 1. Scheduled Tweet (motivation) ---")
    if orchestrator.twitter_scheduler:
        await orchestrator.twitter_scheduler.post_now("motivation")
    else:
        content = await orchestrator.content.generate_scheduled_tweet("motivation")
        print(f"\n  [TWEET] {content}")
    await asyncio.sleep(2)

    # 2. Scheduled Tweet - Wisdom
    print("\n--- 2. Scheduled Tweet (wisdom) ---")
    content = await orchestrator.content.generate_scheduled_tweet("wisdom")
    if orchestrator.twitter_client:
        await orchestrator.twitter_client.post_tweet(content)
    else:
        print(f"\n  [TWEET] {content}")
    await asyncio.sleep(2)

    # 3. Simulated Mention + Reply
    print("\n--- 3. Simulated Mention & Reply ---")
    mention = random.choice(DEMO_MENTIONS)
    print(f"\n  [MENTION] {mention['author']}: {mention['text']}")
    await asyncio.sleep(1)

    reply = await orchestrator.content.generate_reply(
        original_message=mention["text"],
        author=mention["author"],
        platform="twitter",
        is_question="?" in mention["text"]
    )
    if orchestrator.twitter_client:
        await orchestrator.twitter_client.post_tweet(reply, reply_to="demo_mention_id")
    else:
        print(f"\n  [REPLY] {reply}")
    await asyncio.sleep(2)

    # 4. Market Observation
    print("\n--- 4. Market Observation Tweet ---")
    content = await orchestrator.content.generate_scheduled_tweet("market_observation")
    if orchestrator.twitter_client:
        await orchestrator.twitter_client.post_tweet(content)
    else:
        print(f"\n  [TWEET] {content}")
    await asyncio.sleep(2)

    # 5. Milestone Announcement (all platforms)
    print("\n--- 5. Milestone Announcement (all platforms) ---")
    await orchestrator.announce_milestone("holders", "1,000")
    await asyncio.sleep(2)

    # 6. Community Post
    print("\n--- 6. Community Engagement Tweet ---")
    content = await orchestrator.content.generate_scheduled_tweet("community")
    if orchestrator.twitter_client:
        await orchestrator.twitter_client.post_tweet(content)
    else:
        print(f"\n  [TWEET] {content}")
    await asyncio.sleep(1)

    # 7. Telegram Announcement
    print("\n--- 7. Telegram Announcement ---")
    content = await orchestrator.content.generate_scheduled_tweet("motivation")
    if orchestrator.telegram_bot:
        await orchestrator.telegram_bot.send_announcement(content)
    else:
        print(f"\n  [TELEGRAM] {content}")
    await asyncio.sleep(1)

    # 8. Discord Announcement
    print("\n--- 8. Discord Announcement ---")
    content = await orchestrator.content.generate_scheduled_tweet("wisdom")
    if orchestrator.discord_bot:
        await orchestrator.discord_bot.send_announcement(content, embed=True)
    else:
        print(f"\n  [DISCORD] [Embed] {content}")

    print("\n" + "=" * 55)
    print("  DEMO COMPLETE - The Lion rests.")
    print("=" * 55 + "\n")
