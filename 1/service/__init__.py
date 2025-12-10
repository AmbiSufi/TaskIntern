"""Service package for AI and Telegram integration"""

from .ai_service import GroqLocal
from .telegram_chat import TelegramChat

__all__ = ['GroqLocal', 'TelegramChat']

__version__ = '1.0.0'