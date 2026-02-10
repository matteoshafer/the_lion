"""
Settings and Environment Configuration for The Lion

Manages all API keys, environment variables, and runtime configuration.
"""

import os
from dataclasses import dataclass, field
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@dataclass
class ClaudeSettings:
    """Claude API configuration."""
    api_key: str = field(default_factory=lambda: os.getenv("ANTHROPIC_API_KEY", ""))
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 1024
    temperature: float = 0.8  # Slightly creative for personality


@dataclass
class TwitterSettings:
    """Twitter/X API configuration."""
    api_key: str = field(default_factory=lambda: os.getenv("TWITTER_API_KEY", ""))
    api_secret: str = field(default_factory=lambda: os.getenv("TWITTER_API_SECRET", ""))
    access_token: str = field(default_factory=lambda: os.getenv("TWITTER_ACCESS_TOKEN", ""))
    access_secret: str = field(default_factory=lambda: os.getenv("TWITTER_ACCESS_SECRET", ""))
    bearer_token: str = field(default_factory=lambda: os.getenv("TWITTER_BEARER_TOKEN", ""))

    # Rate limits (conservative)
    tweets_per_day: int = 50
    replies_per_hour: int = 10
    likes_per_hour: int = 15


@dataclass
class TelegramSettings:
    """Telegram Bot configuration."""
    bot_token: str = field(default_factory=lambda: os.getenv("TELEGRAM_BOT_TOKEN", ""))
    group_id: str = field(default_factory=lambda: os.getenv("TELEGRAM_GROUP_ID", ""))

    # Rate limits
    messages_per_minute: int = 30


@dataclass
class DiscordSettings:
    """Discord Bot configuration."""
    bot_token: str = field(default_factory=lambda: os.getenv("DISCORD_BOT_TOKEN", ""))
    guild_id: str = field(default_factory=lambda: os.getenv("DISCORD_GUILD_ID", ""))

    # Channel IDs (set after server setup)
    announcements_channel: str = field(default_factory=lambda: os.getenv("DISCORD_ANNOUNCEMENTS_CHANNEL", ""))
    general_channel: str = field(default_factory=lambda: os.getenv("DISCORD_GENERAL_CHANNEL", ""))
    alerts_channel: str = field(default_factory=lambda: os.getenv("DISCORD_ALERTS_CHANNEL", ""))


@dataclass
class SolanaSettings:
    """Solana blockchain configuration."""
    rpc_url: str = field(default_factory=lambda: os.getenv("SOLANA_RPC_URL", "https://api.mainnet-beta.solana.com"))
    token_address: str = field(default_factory=lambda: os.getenv("TOKEN_ADDRESS", ""))

    # Bitquery for pump.fun data
    bitquery_api_key: str = field(default_factory=lambda: os.getenv("BITQUERY_API_KEY", ""))


@dataclass
class DatabaseSettings:
    """Database configuration."""
    path: str = field(default_factory=lambda: os.getenv("DATABASE_PATH", "lion_data.db"))


@dataclass
class Settings:
    """Main settings container."""
    claude: ClaudeSettings = field(default_factory=ClaudeSettings)
    twitter: TwitterSettings = field(default_factory=TwitterSettings)
    telegram: TelegramSettings = field(default_factory=TelegramSettings)
    discord: DiscordSettings = field(default_factory=DiscordSettings)
    solana: SolanaSettings = field(default_factory=SolanaSettings)
    database: DatabaseSettings = field(default_factory=DatabaseSettings)

    # Global settings
    debug: bool = field(default_factory=lambda: os.getenv("DEBUG", "false").lower() == "true")
    log_level: str = field(default_factory=lambda: os.getenv("LOG_LEVEL", "INFO"))

    def validate(self) -> dict:
        """Validate that required settings are configured."""
        issues = {}

        if not self.claude.api_key:
            issues["claude"] = "ANTHROPIC_API_KEY not set"

        if not self.twitter.api_key:
            issues["twitter"] = "Twitter API credentials not set"

        if not self.telegram.bot_token:
            issues["telegram"] = "TELEGRAM_BOT_TOKEN not set"

        if not self.discord.bot_token:
            issues["discord"] = "DISCORD_BOT_TOKEN not set"

        return issues


# Global settings instance
settings = Settings()
