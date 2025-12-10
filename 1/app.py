"""Main application entry point for the Telegram Bot with Groq AI"""

import os
import sys
import asyncio
import logging
import argparse
from pathlib import Path

# Add the current directory to the Python path
sys.path.append(str(Path(__file__).parent))

from service.ai_service import GroqLocal
from service.telegram_chat import TelegramChat


# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)


def load_environment_variables():
    """
    Load environment variables from .env file manually without using python-dotenv.

    Returns:
        dict: Dictionary containing environment variables
    """
    env_vars = {}
    env_file = Path(__file__).parent / '.env'

    if not env_file.exists():
        logger.warning(".env file not found. Using system environment variables.")
        return os.environ

    try:
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                # Skip comments and empty lines
                if line and not line.startswith('#'):
                    # Split on first equals sign
                    if '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        # Remove quotes if present
                        if value.startswith('"') and value.endswith('"'):
                            value = value[1:-1]
                        elif value.startswith("'") and value.endswith("'"):
                            value = value[1:-1]
                        # Set in environment
                        os.environ[key] = value
                        env_vars[key] = value
    except Exception as e:
        logger.error(f"Error loading .env file: {e}")
        raise

    return env_vars


def validate_environment():
    """
    Validate that all required environment variables are set.

    Raises:
        ValueError: If required environment variables are missing
    """
    required_vars = [
        'GROQ_API_KEY',
        'TELEGRAM_BOT_TOKEN'
    ]

    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)

    if missing_vars:
        error_msg = (
            f"Missing required environment variables: {', '.join(missing_vars)}\n"
            "Please copy .env.example to .env and fill in your values."
        )
        raise ValueError(error_msg)

    logger.info("All required environment variables are set.")


def initialize_services(system_prompt_path: str):
    """
    Initialize the AI service and Telegram bot.

    Args:
        system_prompt_path: Path to the system prompt file

    Returns:
        tuple: (GroqLocal instance, TelegramChat instance)
    """
    try:
        # Ensure system prompt file exists
        prompt_file = Path(system_prompt_path)
        if not prompt_file.is_absolute():
            prompt_file = Path(__file__).parent / system_prompt_path

        if not prompt_file.exists():
            logger.warning(f"System prompt file not found at {prompt_file}")
            # Create a default one
            with open(prompt_file, 'w') as f:
                f.write("You are a helpful AI assistant powered by Groq.")
            logger.info(f"Created default system prompt at {prompt_file}")

        # Initialize GroqLocal AI service
        logger.info("Initializing Groq AI service...")
        groq_service = GroqLocal(system_prompt_path=str(prompt_file))
        logger.info(f"Groq AI service initialized with model: {groq_service.model_name}")

        # Initialize Telegram bot with the Groq service
        logger.info("Initializing Telegram bot...")
        telegram_bot = TelegramChat(llm_client=groq_service)
        logger.info("Telegram bot initialized successfully.")

        return groq_service, telegram_bot

    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        raise


def parse_arguments():
    """
    Parse command line arguments.

    Returns:
        argparse.Namespace: Parsed arguments
    """
    parser = argparse.ArgumentParser(
        description="Telegram Bot with Groq AI Integration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python app.py --system-prompt system_prompt.txt
  python app.py -s custom_prompt.txt
  python app.py  # Uses default system_prompt.txt
        """
    )

    parser.add_argument(
        '--system-prompt', '-s',
        type=str,
        default='system_prompt.txt',
        help='Path to the system prompt file (default: system_prompt.txt)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )

    return parser.parse_args()


def main():
    """Main function to run the Telegram bot."""
    # Parse command line arguments
    args = parse_arguments()

    # Update logging level if verbose
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Verbose logging enabled")

    try:
        print("=" * 50)
        print("Telegram Bot with Groq AI - Starting...")
        print("=" * 50)
        print(f"📝 System Prompt File: {args.system_prompt}")

        # Load environment variables
        logger.info("Loading environment variables...")
        env_vars = load_environment_variables()

        # Validate environment
        validate_environment()

        # Initialize services with the provided system prompt path
        groq_service, telegram_bot = initialize_services(args.system_prompt)

        # Display startup information
        print("\n✅ Bot initialized successfully!")
        print(f"🤖 AI Model: {groq_service.model_name}")
        print(f"📱 Telegram Bot: Ready")
        print(f"📄 System Prompt: {args.system_prompt}")
        print("\n" + "=" * 50)
        print("Bot is running! Press Ctrl+C to stop.")
        print("=" * 50 + "\n")

        # Run the bot
        telegram_bot.run()

    except KeyboardInterrupt:
        print("\n\n⚠️  Bot stopped by user (Ctrl+C)")
        logger.info("Bot stopped by user")

    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        logger.error(f"Configuration error: {e}")
        sys.exit(1)

    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        logger.error(f"Unexpected error: {e}", exc_info=True)
        sys.exit(1)

    finally:
        print("\n👋 Goodbye!")


if __name__ == "__main__":
    main()