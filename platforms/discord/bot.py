"""
Discord Bot for The Lion

Community server bot with slash commands and engagement.
"""

import logging
from typing import Optional

import discord
from discord.ext import commands
from discord import app_commands

from config.settings import settings
from core.content_generator import ContentGenerator
from core.memory_manager import MemoryManager

logger = logging.getLogger(__name__)


class LionDiscordBot(commands.Bot):
    """
    Discord bot for The Lion's community server.

    Features:
    - Slash commands
    - Channel announcements
    - Community engagement
    """

    def __init__(
        self,
        content_generator: ContentGenerator,
        memory: MemoryManager
    ):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True

        super().__init__(
            command_prefix="!",
            intents=intents
        )

        self.content = content_generator
        self.memory = memory
        self.settings = settings.discord

        # Register commands
        self._setup_commands()

    def _setup_commands(self):
        """Set up slash commands."""

        @self.tree.command(name="roar", description="The Lion shares motivation")
        async def roar(interaction: discord.Interaction):
            await interaction.response.defer()
            try:
                message = await self.content.generate_scheduled_tweet("motivation")
                await interaction.followup.send(message)

                self.memory.record_interaction(
                    "discord",
                    str(interaction.user.id),
                    "roar_command"
                )
            except Exception as e:
                logger.error(f"Error in /roar: {e}")
                await interaction.followup.send("The lion rests. Try again.")

        @self.tree.command(name="wisdom", description="The Lion shares wisdom")
        async def wisdom(interaction: discord.Interaction):
            await interaction.response.defer()
            try:
                message = await self.content.generate_scheduled_tweet("wisdom")
                await interaction.followup.send(message)

                self.memory.record_interaction(
                    "discord",
                    str(interaction.user.id),
                    "wisdom_command"
                )
            except Exception as e:
                logger.error(f"Error in /wisdom: {e}")
                await interaction.followup.send("Wisdom takes time. Patience.")

        @self.tree.command(name="price", description="Check token price")
        async def price(interaction: discord.Interaction):
            # Will be connected to token tracker
            await interaction.response.send_message(
                "Token tracking coming soon. The pride is building."
            )

        @self.tree.command(name="holders", description="Check holder count")
        async def holders(interaction: discord.Interaction):
            # Will be connected to token tracker
            await interaction.response.send_message(
                "Holder tracking coming soon. The pride grows."
            )

        @self.tree.command(name="pride", description="About The Lion")
        async def pride(interaction: discord.Interaction):
            embed = discord.Embed(
                title="The Lion",
                description="A voice of strength in the crypto wilderness.",
                color=discord.Color.gold()
            )
            embed.add_field(
                name="Philosophy",
                value="Lions don't follow the herd. We lead.",
                inline=False
            )
            embed.add_field(
                name="Community",
                value="The pride moves as one.",
                inline=False
            )
            await interaction.response.send_message(embed=embed)

    async def setup_hook(self):
        """Called when the bot is starting up."""
        # Sync commands to guild (faster) or globally
        if self.settings.guild_id:
            guild = discord.Object(id=int(self.settings.guild_id))
            self.tree.copy_global_to(guild=guild)
            await self.tree.sync(guild=guild)
            logger.info(f"Commands synced to guild {self.settings.guild_id}")
        else:
            await self.tree.sync()
            logger.info("Commands synced globally")

    async def on_ready(self):
        """Called when the bot is ready."""
        logger.info(f"Discord bot ready as {self.user}")

        # Set presence
        activity = discord.Activity(
            type=discord.ActivityType.watching,
            name="the savanna"
        )
        await self.change_presence(activity=activity)

    async def on_message(self, message: discord.Message):
        """Handle incoming messages."""
        # Ignore own messages
        if message.author == self.user:
            return

        # Check if mentioned
        if self.user in message.mentions:
            await self._handle_mention(message)

        # Process commands
        await self.process_commands(message)

    async def _handle_mention(self, message: discord.Message):
        """Handle when The Lion is mentioned."""
        user_id = str(message.author.id)
        username = message.author.display_name

        # Check rate limit
        recent = self.memory.get_user_interaction_count("discord", user_id, hours=1)
        if recent >= 5:
            return

        try:
            # Remove the mention from the text
            text = message.content
            for mention in message.mentions:
                text = text.replace(f"<@{mention.id}>", "").replace(f"<@!{mention.id}>", "")
            text = text.strip()

            if not text:
                return

            response = await self.content.generate_reply(
                original_message=text,
                author=username,
                platform="discord",
                is_question="?" in text
            )

            if response:
                await message.reply(response)

                self.memory.record_interaction("discord", user_id, "mention_reply")
                self.memory.add_conversation(
                    platform="discord",
                    thread_id=str(message.channel.id),
                    user_id=user_id,
                    user_message=text,
                    lion_response=response
                )

        except Exception as e:
            logger.error(f"Error handling mention: {e}")

    async def send_announcement(
        self,
        message: str,
        channel_id: Optional[str] = None,
        embed: bool = False
    ):
        """
        Send an announcement to a channel.

        Args:
            message: Announcement text
            channel_id: Target channel (uses announcements channel by default)
            embed: Whether to send as an embed
        """
        target_id = channel_id or self.settings.announcements_channel

        if not target_id:
            logger.warning("No announcement channel configured")
            return

        try:
            channel = self.get_channel(int(target_id))
            if not channel:
                channel = await self.fetch_channel(int(target_id))

            if embed:
                embed_obj = discord.Embed(
                    description=message,
                    color=discord.Color.gold()
                )
                await channel.send(embed=embed_obj)
            else:
                await channel.send(message)

            logger.info(f"Sent Discord announcement: {message[:50]}...")

        except Exception as e:
            logger.error(f"Failed to send announcement: {e}")

    async def send_milestone_announcement(self, milestone_type: str, value: str):
        """Send a milestone celebration to the announcements channel."""
        try:
            message = await self.content.generate_milestone_post(
                milestone_type=milestone_type,
                value=value,
                platform="discord"
            )

            if message:
                await self.send_announcement(message, embed=True)

        except Exception as e:
            logger.error(f"Error sending milestone announcement: {e}")
