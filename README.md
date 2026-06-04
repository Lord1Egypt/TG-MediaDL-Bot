<div align="center">

# 🎬 TG MediaDL Bot

**Download videos from YouTube, TikTok, Instagram & Twitter/X — right in Telegram**

[![Deploy to Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/Lord1Egypt/TG-MediaDL-Bot&env=BOT_TOKEN&envDescription=BOT_TOKEN%20is%20required.%20Get%20it%20from%20%40BotFather%20on%20Telegram.&envLink=https%3A//github.com/Lord1Egypt/TG-MediaDL-Bot%23configuration&project-name=tg-media-dl-bot&repository-name=tg-media-dl-bot)

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python)](https://github.com/Lord1Egypt/TG-MediaDL-Bot)
[![Flask](https://img.shields.io/badge/Flask-3.0-000000?logo=flask)](https://github.com/Lord1Egypt/TG-MediaDL-Bot)
[![yt--dlp](https://img.shields.io/badge/yt----dlp-Powered-FF0000?logo=youtube)](https://github.com/Lord1Egypt/TG-MediaDL-Bot)
[![Vercel](https://img.shields.io/badge/Vercel-Deploy-000000?logo=vercel)](https://github.com/Lord1Egypt/TG-MediaDL-Bot)

</div>

---

## ✨ Features

| Feature | Details |
|---------|---------|
| 🎬 Video Download | Download MP4 up to 50 MB |
| 🎵 Audio Extraction | Extract M4A/MP3 audio |
| ℹ️ Video Info | Title, duration, views, likes |
| 🌍 1000+ Sites | YouTube, TikTok, Instagram, Twitter/X, Vimeo, Reddit & more |
| ⚡ Webhook | Serverless on Vercel — always on |

---

## 🚀 One-Click Deploy

> Click the button — Vercel will ask for your configuration, then deploy instantly.

[![Deploy to Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https://github.com/Lord1Egypt/TG-MediaDL-Bot&env=BOT_TOKEN&envDescription=BOT_TOKEN%20is%20required.%20Get%20it%20from%20%40BotFather%20on%20Telegram.&envLink=https%3A//github.com/Lord1Egypt/TG-MediaDL-Bot%23configuration&project-name=tg-media-dl-bot&repository-name=tg-media-dl-bot)

After deploying, visit `https://your-app.vercel.app` to see the setup wizard and register your Telegram webhook.

---

## 🤖 Commands

| Command | Description |
|---------|-------------|
| `/start` | Welcome message |
| `/help` | Show all commands |
| `/dl `<url>`` | Download video (up to 50 MB) |
| `/audio `<url>`` | Download audio only |
| `/info `<url>`` | Show video metadata without downloading |

---

## ⚙️ Configuration

| Variable | Description | Required |
|----------|-------------|----------|
| `BOT_TOKEN` | Your token from @BotFather | ✅ REQUIRED |

### Getting your Bot Token
1. Open Telegram → start a chat with [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow the prompts
3. Copy the token (format: `123456:ABC-DEF1234...`)

---

## 🛠️ Manual Deploy

```bash
git clone https://github.com/Lord1Egypt/TG-MediaDL-Bot
cd TG-MediaDL-Bot
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your tokens
```

Deploy with Vercel CLI:
```bash
npm i -g vercel
vercel --prod
```

Then visit `https://your-app.vercel.app` → click **Set Webhook**.

---

## 📁 Project Structure

```
TG-MediaDL-Bot/
├── api/
│   ├── __init__.py
│   └── index.py       # Flask webhook handler + setup page
├── requirements.txt
├── runtime.txt        # python-3.11
├── vercel.json        # Vercel build config
└── .env.example
```

---

## ⚠️ Notes

Files larger than 50 MB cannot be sent via Telegram — the bot will send a direct link instead. Some platforms may require login cookies for private content.

---

<div align="center">

Made with ❤️ by [Lord1Egypt](https://github.com/Lord1Egypt)

⭐ If this bot helped you, star the repo!

</div>
