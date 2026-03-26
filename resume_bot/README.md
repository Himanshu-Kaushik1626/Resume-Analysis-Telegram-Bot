# AI Resume Analyzer Telegram Bot

A complete Telegram bot that takes a Job Description and a Resume (PDF/DOCX), extracts the text, and analyzes it using Anthropic's Claude AI. If the match score is below 75, it automatically generates three custom-styled downloadable resume templates for the user.

## Features
- Full async support via `python-telegram-bot` v20+
- Support for `pdf`, `docx`, and `txt` file parsing and text ingestion.
- Integration with Anthropic's Claude API for precise and structured ATS analysis.
- Real-time programmatic generation of multiple `.docx` templates.
- Automatic temporary file cleanup.

## Setup Instructions

### Prerequisites
- Python 3.9+
- A valid Telegram Bot Token from [@BotFather](https://t.me/BotFather)
- A valid Anthropic API Key from [Anthropic Console](https://console.anthropic.com/)

### Installation & Run Locally

1. **Clone or Extract Project:**
   ```bash
   cd resume_bot
   ```

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Environment Variables:**
   - Copy `.env.example` to `.env`
   - Fill in your API keys in the `.env` file:
     ```env
     TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
     ANTHROPIC_API_KEY=your_anthropic_api_key_here
     ```

4. **Run the Bot:**
   ```bash
   python main.py
   ```

### Deploying for Free on Railway.app

1. Fork or push this repository to your GitHub account.
2. Sign up on [Railway.app](https://railway.app/).
3. Create a **New Project** -> **Deploy from GitHub repo**.
4. Select your repository.
5. Once added, go to **Variables** settings in Railway.
6. Add `TELEGRAM_BOT_TOKEN` and `ANTHROPIC_API_KEY` with your respective keys.
7. Railway will automatically detect the Python project, install `requirements.txt`, and run `python main.py`. No Procfile needed for default setups!
