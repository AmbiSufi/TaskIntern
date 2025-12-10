# Project Setup Guide

This guide will help you set up the interview project environment with all necessary dependencies and API keys.

## Prerequisites

- Python 3.8 or higher
- Git
- A Telegram account
- A GitHub account (for submission)

## Step 1: Clone the Repository

```bash
git clone <repository-url>
cd TaskIntern
```

## Step 2: Install Dependencies

Navigate to the project directory and install Python dependencies:

```bash
cd 1/
pip install -r requirements.txt
```

## Step 3: Obtain API Keys

### 3.1 Groq API Key

Groq provides high-performance AI inference. To get your API key:

1. **Sign up for Groq Cloud**:
   - Visit [https://console.groq.com](https://console.groq.com)
   - Click "Sign Up" and create a new account
   - Verify your email address

2. **Generate API Key**:
   - Once logged in, navigate to [https://console.groq.com/keys](https://console.groq.com/keys)
   - Click "Create API Key"
   - Give your key a name (e.g., "TaskIntern Bot")
   - Copy the generated API key immediately (you won't be able to see it again)

3. **Check Rate Limits**:
   - Free tier includes:
     - 30 requests per minute
     - 14,400 requests per day
   - Available models: Mixtral-8x7b, LLaMA2-70b, and others

### 3.2 Telegram Bot Token

To create a Telegram bot and get its token:

1. **Open Telegram and find BotFather**:
   - Open Telegram app (mobile or desktop)
   - Search for `@BotFather` (official Telegram bot)
   - Start a conversation with BotFather

2. **Create a New Bot**:
   ```
   Send: /newbot

   BotFather will ask: "What's the name of your bot?"
   Send: TaskIntern Order Bot (or your preferred name)

   BotFather will ask: "What's the username for your bot?"
   Send: TaskInternOrderBot (must end with 'bot' or 'Bot')
   ```

3. **Get Your Token**:
   - BotFather will provide a token like: `7355609854:AAF9X0mP3kYnR3hAbc123defGHI456jklMNO`
   - Save this token securely

4. **Configure Bot Settings** (Optional):
   ```
   /setdescription - Set bot description
   /setabouttext - Set about text
   /setuserpic - Set bot profile picture
   /setcommands - Set bot commands menu
   ```

5. **Test Your Bot**:
   - Search for your bot by its username in Telegram
   - Send `/start` to initiate conversation

### 3.3 Telegram API ID and Hash (Optional)

These are only needed for advanced features:

1. Visit [https://my.telegram.org](https://my.telegram.org)
2. Log in with your phone number
3. Go to "API development tools"
4. Create a new application
5. Copy the `api_id` and `api_hash`

## Step 4: Configure Environment Variables

1. **Copy the example environment file**:
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` file** and add your keys:
   ```env
   # Groq API Configuration
   GROQ_API_KEY=gsk_abcdefghijklmnopqrstuvwxyz123456789
   GROQ_MODEL_NAME=mixtral-8x7b-32768

   # Model Parameters
   TEMPERATURE=0.7
   MAX_TOKENS=2048

   # Telegram Bot Configuration
   TELEGRAM_BOT_TOKEN=7355609854:AAF9X0mP3kYnR3hAbc123defGHI456jklMNO
   TELEGRAM_API_ID=12345678        # Optional
   TELEGRAM_API_HASH=abcdef123456   # Optional
   ```

## Step 5: Database Setup

The project includes pre-configured SQLite databases in the `databases/` directory:

- `ecommerce_orders.db` - Order management data
- `ecommerce_customers.db` - Customer profiles
- `support_tickets.db` - Support ticket history
- `multilingual_tickets.db` - Multi-language support data

These databases are already populated with sample data. No additional setup is required.

To explore the databases:
```bash
# Install SQLite browser (optional)
# macOS
brew install --cask db-browser-for-sqlite

# Ubuntu/Debian
sudo apt-get install sqlitebrowser

# Or use command line
sqlite3 databases/ecommerce_orders.db
.tables  # List all tables
.schema  # Show table structures
.quit    # Exit
```

## Step 6: Test the Setup

1. **Run the bot**:
   ```bash
   python app.py --system-prompt system_prompt.txt
   ```

2. **Expected output**:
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

3. **Test in Telegram**:
   - Open your bot in Telegram
   - Send `/start` to initialize
   - Try asking: "Show me order status for order 123"

## Troubleshooting

### Common Issues and Solutions

1. **ModuleNotFoundError**:
   ```bash
   # Ensure you're in the correct directory
   cd 1/
   # Reinstall dependencies
   pip install -r requirements.txt
   ```

2. **GROQ_API_KEY not found**:
   - Verify `.env` file exists and contains the key
   - Check for typos in the variable name
   - Ensure no quotes around the API key value

3. **Telegram Bot Not Responding**:
   - Verify bot token is correct
   - Check bot is not already running elsewhere
   - Ensure you've started conversation with `/start`

4. **Database Connection Errors**:
   - Verify `databases/` directory exists
   - Check file permissions: `chmod 644 databases/*.db`
   - Ensure SQLite is installed: `python -c "import sqlite3"`

5. **Rate Limit Errors**:
   - Groq free tier: 30 requests/minute
   - Implement exponential backoff
   - Consider upgrading to paid tier

## Development Tips

### Testing Without Telegram

For development, you can test the AI components directly:

```python
# test_groq.py
from service.ai_service import GroqLocal

# Initialize with your system prompt
groq = GroqLocal(system_prompt_path="system_prompt.txt")

# Test a query
response = groq.query("What is order status for order 123?")
print(response)
```

### Debugging

Enable verbose logging:
```bash
python app.py --verbose
```

Check logs for detailed error messages and API responses.

### Database Queries

Example queries to understand the data:

```sql
-- Check order statuses
SELECT order_id, order_status, order_purchase_timestamp
FROM olist_orders_dataset
LIMIT 10;

-- Find customer orders
SELECT * FROM olist_orders_dataset
WHERE customer_id = 'specific_customer_id';

-- Get support tickets
SELECT * FROM customer_support_tickets
WHERE Ticket_Status = 'Open';
```

## Security Notes

- **Never commit `.env` file** to version control
- Keep API keys secure and rotate regularly
- Use environment variables for all sensitive data
- Implement rate limiting for production use
- Validate all user inputs before database queries

## Additional Resources

- [Groq Documentation](https://console.groq.com/docs)
- [LangChain Documentation](https://python.langchain.com/docs/get_started/introduction)
- [Telegram Bot API](https://core.telegram.org/bots/api)
- [python-telegram-bot Documentation](https://docs.python-telegram-bot.org/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)

## Support

If you encounter issues not covered here:

1. Check the [task.md](1/task.md) file for assignment requirements
2. Review error messages carefully
3. Document assumptions in `ASSUMPTIONS.md`
4. Proceed with your best interpretation

Good luck with the assignment!