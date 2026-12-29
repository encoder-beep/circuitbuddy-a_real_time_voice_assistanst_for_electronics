
Real-time voice assistant prototype for electronics, built with AI assistance.

## Project Structure

* `bot.py` — Groq-based bot entry point
* `bot_openai.py` — OpenAI-compatible bot entry point
* `tools.py` — Helper tools used by the assistant
* `test_tools.py` — Tests for the tool helpers
* `requirements.txt` — Python dependencies
* `env.example` — Template for required environment variables

## Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv .venv
   # Windows: .venv\Scripts\activate
   # macOS/Linux: source .venv/bin/activate

   # CircuitBuddy
    python -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp env.example .env        # add your three API keys
    python test_tools.py       # no keys needed
    python bot.py              # open http://localhost:7860/client
# CircuitBuddy
