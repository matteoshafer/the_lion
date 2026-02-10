"""
Telegram Bot for The Lion

Community management bot for Telegram groups.
"""

import random
import logging
from typing import Optional

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

from config.settings import settings
from config.schedules import SCHEDULE_CONFIG
from core.content_generator import ContentGenerator
from core.memory_manager import MemoryManager

logger = logging.getLogger(__name__)


class LionTelegramBot:
    """
    Telegram bot for The Lion's community.

    Features:
    - Bot commands (/price, /roar, /wisdom, etc.)
    - Community engagement responses
    - Announcement broadcasts
    """

    def __init__(
        self,
        content_generator: ContentGenerator,
        memory: MemoryManager
    ):
        self.content = content_generator
        self.memory = memory
        self.config = SCHEDULE_CONFIG["telegram"]

        self.app = Application.builder().token(
            settings.telegram.bot_token
        ).build()

        self._setup_handlers()

    def _setup_handlers(self):
        """Register all command and message handlers."""
        # Commands
        self.app.add_handler(CommandHandler("start", self.cmd_start))
        self.app.add_handler(CommandHandler("roar", self.cmd_roar))
        self.app.add_handler(CommandHandler("wisdom", self.cmd_wisdom))
        self.app.add_handler(CommandHandler("price", self.cmd_price))
        self.app.add_handler(CommandHandler("holders", self.cmd_holders))
        self.app.add_handler(CommandHandler("help", self.cmd_help))

        # Message handler for group chat
        self.app.add_handler(
            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                self.handle_message
            )
        )

        logger.info("Telegram handlers configured")

    async def cmd_start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command."""
        welcome = """Welcome to The Lion's Pride.

I am The Lion - a voice of strength in the crypto wilderness.

Commands:
/roar - Receive motivation
/wisdom - Receive wisdom
/price - Check token price
/holders - See holder count
/help - Show this message

The pride moves as one."""

        await update.message.reply_text(welcome)

    async def cmd_roar(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /roar command - send motivational content."""
        try:
            message = await self.content.generate_scheduled_tweet("motivation")
            await update.message.reply_text(message)

            self.memory.record_interaction(
                "telegram",
                str(update.effective_user.id),
                "roar_command"
            )
        except Exception as e:
            logger.error(f"Error in /roar: {e}")
            await update.message.reply_text("The lion rests. Try again shortly.")

    async def cmd_wisdom(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /wisdom command - share wisdom."""
        try:
            message = await self.content.generate_scheduled_tweet("wisdom")
            await update.message.reply_text(message)

            self.memory.record_interaction(
                "telegram",
                str(update.effective_user.id),
                "wisdom_command"
            )
        except Exception as e:
            logger.error(f"Error in /wisdom: {e}")
            await update.message.reply_text("Wisdom takes time. Patience.")

    async def cmd_price(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /price command - show token price."""
        # This will be connected to token tracker later
        await update.message.reply_text(
            "Token tracking coming soon. The pride is building."
        )

    async def cmd_holders(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /holders command - show holder count."""
        # This will be connected to token tracker later
        await update.message.reply_text(
            "Holder tracking coming soon. The pride grows."
        )

    async def cmd_help(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command."""
        await self.cmd_start(update, context)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle group messages.

        The Lion responds when:
        - Directly mentioned
        - Occasionally to relevant messages
        """
        if not update.message or not update.message.text:
            return

        text = update.message.text.lower()
        user_id = str(update.effective_user.id)
        username = update.effective_user.first_name or "friend"

        # Check if The Lion is mentioned
        mentioned = "lion" in text or "the lion" in text

        # Random engagement chance
        random_engage = random.random() < self.config.get("response_chance", 0.1)

        if not mentioned and not random_engage:
            return

        # Check rate limit
        recent_responses = self.memory.get_user_interaction_count(
            "telegram", user_id, hours=1
        )
        max_responses = self.config.get("max_responses_per_hour", 10)

        if recent_responses >= max_responses:
            return

        try:
            # Generate response
            response = await self.content.generate_reply(
                original_message=update.message.text,
                author=username,
                platform="telegram",
                is_question="?" in text
            )

            if response:
                await update.message.reply_text(response)

                self.memory.record_interaction("telegram", user_id, "reply")
                self.memory.add_conversation(
                    platform="telegram",
                    thread_id=str(update.message.message_id),
                    user_id=user_id,
                    user_message=update.message.text,
                    lion_response=response
                )

        except Exception as e:
            logger.error(f"Error responding to message: {e}")

    async def send_announcement(self, message: str, chat_id: Optional[str] = None):
        """
        Send an announcement to the main group.

        Args:
            message: Announcement text
            chat_id: Override chat ID (uses configured group by default)
        """
        target_chat = chat_id or settings.telegram.group_id

        if not target_chat:
            logger.warning("No Telegram group configured for announcements")
            return

        try:
            await self.app.bot.send_message(
                chat_id=target_chat,
                text=message
            )
            logger.info(f"Sent Telegram announcement: {message[:50]}...")
        except Exception as e:
            logger.error(f"Failed to send announcement: {e}")

    def run(self):
        """Run the bot (blocking)."""
        logger.info("Starting Telegram bot...")
        self.app.run_polling(allowed_updates=Update.ALL_TYPES)

    async def start_async(self):
        """Start the bot asynchronously."""
        await self.app.initialize()
        await self.app.start()
        await self.app.updater.start_polling()
        logger.info("Telegram bot started")

    async def stop_async(self):
        """Stop the bot asynchronously."""
        await self.app.updater.stop()
        await self.app.stop()
        await self.app.shutdown()
        logger.info("Telegram bot stopped")
