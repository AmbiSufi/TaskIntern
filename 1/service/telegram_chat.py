"""Telegram Chat service for handling bot interactions"""

import os
import logging
from typing import Optional, Dict, Any
from telegram import Update, Bot
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    ConversationHandler
)

from .ai_service import GroqLocal

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


class TelegramChat:
    """
    Telegram chat bot class that integrates with GroqLocal LLM.

    This class handles Telegram bot initialization, message processing,
    and sending responses using the GroqLocal AI service.
    """

    def __init__(self, llm_client: GroqLocal):
        """
        Initialize TelegramChat with an LLM client.

        Args:
            llm_client: An instance of GroqLocal for AI processing

        Raises:
            TypeError: If llm_client is not an instance of GroqLocal
        """
        # Type checking to ensure llm_client is GroqLocal
        if not isinstance(llm_client, GroqLocal):
            raise TypeError(f"llm_client must be an instance of GroqLocal, got {type(llm_client)}")

        self.llm = llm_client
        self.token = os.getenv("TELEGRAM_BOT_TOKEN")

        if not self.token:
            raise ValueError("TELEGRAM_BOT_TOKEN not found in environment variables")

        # Initialize the application
        self.application = Application.builder().token(self.token).build()

        # User session storage (in production, use a proper database)
        self.user_sessions: Dict[int, Dict[str, Any]] = {}

        # Setup handlers
        self._setup_handlers()

    def _setup_handlers(self):
        """Set up command and message handlers for the bot."""
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("clear", self.clear_command))
        self.application.add_handler(CommandHandler("history", self.history_command))

        # Message handler for all text messages
        self.application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message)
        )

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle the /start command.

        Args:
            update: Telegram update object
            context: Callback context
        """
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name

        # Initialize user session if not exists
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {
                "name": user_name,
                "message_count": 0
            }

        welcome_message = (
            f"Hello {user_name}! 👋\n\n"
            "I'm your AI assistant powered by Groq and LangChain.\n"
            "You can ask me anything, and I'll do my best to help!\n\n"
            "Available commands:\n"
            "/help - Show available commands\n"
            "/clear - Clear conversation history\n"
            "/history - Show conversation history\n"
        )

        await update.message.reply_text(welcome_message)

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle the /help command.

        Args:
            update: Telegram update object
            context: Callback context
        """
        help_text = (
            "📚 **Available Commands:**\n\n"
            "/start - Start the bot and get a welcome message\n"
            "/help - Show this help message\n"
            "/clear - Clear your conversation history\n"
            "/history - View your conversation history\n\n"
            "Just send me a message and I'll respond using AI!"
        )

        await update.message.reply_text(help_text, parse_mode='Markdown')

    async def clear_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle the /clear command to clear conversation history.

        Args:
            update: Telegram update object
            context: Callback context
        """
        user_id = update.effective_user.id

        # Clear the LLM memory for this user
        # Note: In a production app, you'd want separate LLM instances per user
        self.llm.clear_memory()

        # Reset user session message count
        if user_id in self.user_sessions:
            self.user_sessions[user_id]["message_count"] = 0

        await update.message.reply_text("✅ Conversation history has been cleared!")

    async def history_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle the /history command to show conversation history.

        Args:
            update: Telegram update object
            context: Callback context
        """
        history = self.llm.get_conversation_history()

        if not history:
            await update.message.reply_text("No conversation history yet. Start chatting!")
            return

        # Format history for display
        history_text = "📜 **Conversation History:**\n\n"
        for i, msg in enumerate(history[-10:], 1):  # Show last 10 messages
            role = "You" if msg["role"] == "user" else "Bot"
            content = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
            history_text += f"{i}. **{role}:** {content}\n\n"

        await update.message.reply_text(history_text, parse_mode='Markdown')

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """
        Handle incoming text messages and send AI-generated responses.

        Args:
            update: Telegram update object
            context: Callback context
        """
        user_id = update.effective_user.id
        user_message = update.message.text

        # Initialize user session if not exists
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {
                "name": update.effective_user.first_name,
                "message_count": 0
            }

        # Update message count
        self.user_sessions[user_id]["message_count"] += 1

        try:
            # Send typing action to show the bot is processing
            await context.bot.send_chat_action(
                chat_id=update.effective_chat.id,
                action="typing"
            )

            # Prepare context for the LLM
            context_data = {
                "user_name": self.user_sessions[user_id]["name"],
                "message_count": self.user_sessions[user_id]["message_count"],
                "platform": "Telegram"
            }

            # Get response from LLM
            ai_response = self.llm.query(user_message, context=context_data)

            # Send the response back to the user
            await self.reply_on_message(update, ai_response)

            # Log the interaction
            logger.info(f"User {user_id}: {user_message[:50]}...")
            logger.info(f"Bot response: {ai_response[:50]}...")

        except Exception as e:
            error_message = "Sorry, I encountered an error processing your message. Please try again."
            await update.message.reply_text(error_message)
            logger.error(f"Error handling message: {str(e)}")

    async def reply_on_message(self, update: Update, response: str):
        """
        Send a reply to the user's message.

        Args:
            update: Telegram update object
            response: The response text to send
        """
        # Split long messages if needed (Telegram has a 4096 character limit)
        max_length = 4000
        if len(response) <= max_length:
            await update.message.reply_text(response)
        else:
            # Split into chunks
            chunks = [response[i:i+max_length] for i in range(0, len(response), max_length)]
            for chunk in chunks:
                await update.message.reply_text(chunk)

    def run(self):
        """Start the bot and run it until interrupted."""
        logger.info("Starting Telegram bot...")
        print("Bot is running! Press Ctrl+C to stop.")

        # Run the bot
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)

    async def send_message(self, chat_id: int, text: str):
        """
        Send a message to a specific chat.

        Args:
            chat_id: The Telegram chat ID
            text: The message text to send
        """
        bot = Bot(token=self.token)
        await bot.send_message(chat_id=chat_id, text=text)

    def __repr__(self) -> str:
        """String representation of the TelegramChat instance."""
        return f"TelegramChat(llm={self.llm})"