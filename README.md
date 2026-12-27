# ELAA Premium Education Bot

🧠 **ELITE MENTOR** - Sizning Ikkinchi Miyangiz

Telegram bot for teaching Logistics, Geopolitics, Aviation, and Mathematics in Uzbek language.

## 4 Pillars

- 🌍 **Global Logistika** - Supply Chain, Incoterms, International Trade
- ♟️ **Geopolitika** - World Politics, Grand Strategy
- ✈️ **Aviatsiya & Fizika** - Aerodynamics, Flight Physics
- ⚛️ **Oliy Matematika** - Optimization, Statistics

## Deployment to Railway (FREE)

### Step 1: Create GitHub Repository

```bash
cd premium_bot
git init
git add .
git commit -m "Initial commit: ELAA Premium Bot"
git remote add origin https://github.com/YOUR_USERNAME/premium-bot.git
git push -u origin main
```

### Step 2: Deploy to Railway

1. Go to [railway.app](https://railway.app)
2. Click "Start a New Project"
3. Select "Deploy from GitHub repo"
4. Choose your repository
5. Add environment variables:
   - `BOT_TOKEN` = `8584734325:AAEW756RlaJNS8P_QdPLTjvjiXfoBUr41xc`
   - `WEBHOOK_URL` = `https://YOUR-APP.up.railway.app`

### Step 3: Set Webhook URL

After deployment, copy your Railway app URL and update the `WEBHOOK_URL` environment variable.

## Local Testing

```bash
pip install -r requirements.txt
python bot.py
```

## Commands

| Command | Description |
|---------|-------------|
| /start | Start lesson |
| /task | Get practical task |
| /exam | Start exam |
| /analyze | Geopolitical analysis |
| /categories | View topics |
| /status | View progress |
| /help | Help menu |

## PDF Upload

Send any PDF file to the bot - it will:
1. Download and parse the PDF
2. Add content to knowledge base
3. Teach based on that content

## Files

- `bot.py` - Main Telegram bot with webhook
- `knowledge_base.py` - Dynamic knowledge system
- `elaa_system.py` - Teaching methodology
- `requirements.txt` - Python dependencies
- `Procfile` - Railway deployment config
