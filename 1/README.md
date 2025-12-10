# Telegram Bot with Groq AI Integration

A Telegram bot powered by Groq's LLM through LangChain, providing intelligent conversational AI capabilities.

## Features

- 🤖 **AI-Powered Conversations**: Leverages Groq's powerful language models
- 💬 **Telegram Integration**: Seamless integration with Telegram's messaging platform
- 🧠 **Conversation Memory**: Maintains context across messages for coherent conversations
- ⚡ **Fast Response Times**: Utilizes Groq's high-performance inference
- 🛠️ **Modular Architecture**: Clean separation of AI service and Telegram handler

## Project Structure

```
1/
├── service/
│   ├── __init__.py
│   ├── ai_service.py      # GroqLocal class for LLM integration
│   └── telegram_chat.py   # TelegramChat class for bot handling
├── databases/              # SQLite databases for e-commerce data
│   ├── ecommerce_orders.db
│   ├── ecommerce_customers.db
│   ├── support_tickets.db
│   └── multilingual_tickets.db
├── app.py                  # Main application entry point
├── system_prompt.txt      # System prompt for the AI
├── requirements.txt       # Python dependencies
├── task.md               # Interview assignment details
├── .env.example          # Environment variables template
├── .gitignore            # Git ignore file
└── README.md             # This file
```

## Prerequisites

- Python 3.8 or higher
- Groq API key (get it from [Groq Console](https://console.groq.com))
- Telegram Bot Token (create a bot via [@BotFather](https://t.me/botfather))

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd 1/
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   cp .env.example .env
   ```

   Edit `.env` and add your credentials:
   ```env
   GROQ_API_KEY=your_groq_api_key_here
   TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
   ```

4. **Customize the system prompt (optional):**

   Edit `system_prompt.txt` to customize the AI's behavior and personality.

## Interview Assignment

This project includes an interview assignment for implementing an e-commerce order management system. See [task.md](task.md) for detailed requirements.

### Available Databases

The project includes pre-configured SQLite databases in the `databases/` directory:

| Database | Description | Main Tables |
|----------|-------------|-------------|
| `ecommerce_orders.db` | Brazilian e-commerce order data | orders, customers, items, payments |
| `ecommerce_customers.db` | Customer demographics and behavior | customer profiles with CLV |
| `support_tickets.db` | Customer support ticket system | ticket history and resolutions |
| `multilingual_tickets.db` | Multi-language support data | tickets in multiple languages |

## Usage

### Running the Bot

#### Basic Usage:
```bash
python app.py
```

#### With Custom System Prompt:
```bash
python app.py --system-prompt custom_prompt.txt
# or
python app.py -s /path/to/your/prompt.txt
```

#### With Verbose Logging:
```bash
python app.py --verbose
# or
python app.py -v
```

#### View Help:
```bash
python app.py --help
```

The bot will start and display:
```
==================================================
Telegram Bot with Groq AI - Starting...
==================================================
📝 System Prompt File: system_prompt.txt

✅ Bot initialized successfully!
🤖 AI Model: mixtral-8x7b-32768
📱 Telegram Bot: Ready
📄 System Prompt: system_prompt.txt

==================================================
Bot is running! Press Ctrl+C to stop.
==================================================
```

### Telegram Commands

Once the bot is running, interact with it on Telegram:

- `/start` - Initialize the bot and get a welcome message
- `/help` - Show available commands
- `/clear` - Clear conversation history
- `/history` - View recent conversation history
- Send any text message to chat with the AI

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `GROQ_API_KEY` | Your Groq API key | Required |
| `GROQ_MODEL_NAME` | Groq model to use | `mixtral-8x7b-32768` |
| `TELEGRAM_BOT_TOKEN` | Telegram bot token | Required |
| `TEMPERATURE` | Model temperature (0-1) | `0.7` |
| `MAX_TOKENS` | Maximum response tokens | `2048` |

### Command Line Arguments

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--system-prompt` | `-s` | Path to the system prompt file | `system_prompt.txt` |
| `--verbose` | `-v` | Enable verbose logging | `False` |
| `--help` | `-h` | Show help message and exit | - |

### Available Groq Models

- `mixtral-8x7b-32768` (default) - Mixtral 8x7B with 32k context
- `llama2-70b-4096` - LLaMA 2 70B
- `gemma-7b-it` - Gemma 7B Instruct

## Architecture

### GroqLocal Class (`ai_service.py`)

- Initializes LangChain's ChatGroq client
- Manages conversation memory
- Handles query processing with context
- Loads and manages system prompts

Key Methods:
- `query(message, context)` - Process user messages
- `clear_memory()` - Reset conversation history
- `get_conversation_history()` - Retrieve past messages
- `set_system_prompt(prompt)` - Update system prompt

### TelegramChat Class (`telegram_chat.py`)

- Manages Telegram bot initialization
- Handles command processing
- Routes messages to AI service
- Manages user sessions

Key Methods:
- `handle_message()` - Process incoming messages
- `reply_on_message()` - Send AI responses
- `run()` - Start the bot polling loop

## Development

### Adding New Commands

To add new Telegram commands, update the `_setup_handlers()` method in `telegram_chat.py`:

```python
self.application.add_handler(
    CommandHandler("your_command", self.your_command_handler)
)
```

### Customizing AI Behavior

Modify the system prompt in `system_prompt.txt` to change the AI's personality, knowledge base, or response style.

### Extending LLM Capabilities

Add new methods to the `GroqLocal` class to implement features like:
- Tool/function calling
- Structured output parsing
- Multi-turn conversation strategies

## Error Handling

The application includes comprehensive error handling:
- Environment variable validation
- API key verification
- Network error recovery
- Message length limits (4096 chars for Telegram)

## Security Considerations

- Never commit `.env` files with real credentials
- Keep API keys secure and rotate regularly
- Consider implementing rate limiting for production use
- Add user authentication for sensitive operations

## Troubleshooting

### Bot not responding
- Verify `TELEGRAM_BOT_TOKEN` is correct
- Check bot is not already running elsewhere
- Ensure internet connectivity

### AI errors
- Verify `GROQ_API_KEY` is valid
- Check Groq API status
- Review model availability and limits

### Memory issues
- Clear conversation history with `/clear`
- Restart the bot to reset all sessions
- Consider implementing persistent storage for production

## License

This project is for educational/interview purposes.

## Support

For issues or questions:
1. Check the error logs in the console
2. Verify all environment variables are set
3. Ensure all dependencies are installed correctly