# Emergency Mode — Setup

## 1. Create Your Telegram Bot

1. Open Telegram, search for **@BotFather**
2. Send `/newbot`
3. Name it whatever you want (e.g., "See Ahead Emergency")
4. Copy the bot token

## 2. Get Your Telegram User ID

1. Open Telegram, search for **@userinfobot**
2. Send it any message
3. It replies with your user ID — copy it

## 3. Get an Anthropic API Key

1. Go to console.anthropic.com
2. Create an API key
3. Copy it

## 4. Configure

```bash
cd emergency-bot
cp .env.example .env
```

Edit `.env` with your values:
```
TELEGRAM_BOT_TOKEN=your-bot-token
ANTHROPIC_API_KEY=your-api-key
LAURENCE_TELEGRAM_ID=your-telegram-id
```

## 5. Install & Run

```bash
pip install -r requirements.txt
python bot.py
```

The bot is now live. Open Telegram, find your bot, send `/start`.

## 6. Fill In Your Situations

The `situations/` folder has templates. Copy them, rename them, fill in your real details:
- `family-court.md` — your position, rights, their tactics
- `third-party-social-worker.md` — specific to each person
- Add as many as you need

The bot reads ALL `.md` files in `situations/` every time you message it. Keep them current.

## 7. Using It

Just message the bot. Tell it what's happening. It gives you one move.

- `/start` — activate
- `/clear` — reset conversation (fresh context)
- Text message — get your one move
- Voice message — not supported yet, type instead

## Logs

Every interaction is saved in `logs/` as daily JSONL files. These will feed into the Situation Room later for post-incident replay.
