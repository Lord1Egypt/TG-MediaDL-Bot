import os
import tempfile
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

TOKEN = os.environ.get("BOT_TOKEN", "")
API = f"https://api.telegram.org/bot{TOKEN}"

BOT_NAME = "TG MediaDL Bot"
BOT_EMOJI = "🎬"
GITHUB_REPO = "https://github.com/Lord1Egypt/TG-MediaDL-Bot"

ENV_VARS = [
    ("BOT_TOKEN", "Your token from @BotFather", "REQUIRED"),
]

HELP_TEXT = (
    "🎬 *TG MediaDL Bot — Commands*\n\n"
    "`/dl <url>` — Download video (up to 50 MB)\n"
    "`/audio <url>` — Download audio only\n"
    "`/info <url>` — Show video info without downloading\n\n"
    "✅ *Supported:* YouTube · TikTok · Instagram · Twitter/X\n"
    "Facebook · Vimeo · Reddit and 1000+ more\n\n"
    "📌 *Example:*\n"
    "`/dl https://youtube.com/watch?v=dQw4w9WgXcQ`"
)

WELCOME = (
    "👋 Welcome to *TG MediaDL Bot*!\n\n"
    "Download videos from YouTube, TikTok, Instagram, Twitter/X and 1000+ sites.\n\n"
    + HELP_TEXT
)


def send(chat_id, text, parse_mode="Markdown"):
    requests.post(f"{API}/sendMessage", json={
        "chat_id": chat_id, "text": text,
        "parse_mode": parse_mode, "disable_web_page_preview": True,
    }, timeout=10)


def action(chat_id, act="upload_document"):
    requests.post(f"{API}/sendChatAction", json={"chat_id": chat_id, "action": act}, timeout=5)


def get_info(url):
    import yt_dlp
    with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True, "noplaylist": True}) as ydl:
        return ydl.extract_info(url, download=False)


def download_media(url, tmpdir, audio_only=False):
    import yt_dlp
    fmt = (
        "bestaudio[ext=m4a]/bestaudio[ext=mp3]/bestaudio"
        if audio_only else
        "best[ext=mp4][filesize<48M]/best[filesize<48M]/best[height<=720][ext=mp4]/best[height<=720]"
    )
    prefix = "audio" if audio_only else "video"
    opts = {
        "quiet": True, "no_warnings": True, "noplaylist": True,
        "format": fmt, "outtmpl": os.path.join(tmpdir, f"{prefix}.%(ext)s"),
    }
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(url, download=True)
    for f in os.listdir(tmpdir):
        if f.startswith(prefix):
            return os.path.join(tmpdir, f), info
    return None, info


def process(update):
    msg = update.get("message") or update.get("edited_message")
    if not msg:
        return
    chat_id = msg["chat"]["id"]
    text = msg.get("text", "")
    if not text:
        return

    parts = text.split(maxsplit=1)
    cmd = parts[0].lstrip("/").split("@")[0].lower()
    arg = parts[1].strip() if len(parts) > 1 else ""

    if cmd == "start":
        send(chat_id, WELCOME)
        return
    if cmd == "help":
        send(chat_id, HELP_TEXT)
        return

    if cmd == "info":
        if not arg:
            send(chat_id, "❌ Usage: `/info <url>`")
            return
        action(chat_id, "typing")
        try:
            info = get_info(arg)
            d = int(info.get("duration") or 0)
            m, s = divmod(d, 60)
            send(chat_id, (
                f"📹 *{info.get('title', 'Unknown')[:80]}*\n\n"
                f"👤 Uploader: `{info.get('uploader', 'Unknown')}`\n"
                f"⏱ Duration: `{m}:{s:02d}`\n"
                f"👁 Views: `{info.get('view_count', 0):,}`\n"
                f"👍 Likes: `{info.get('like_count', 0):,}`\n"
                f"🌐 Site: `{info.get('extractor_key', info.get('extractor', 'Unknown'))}`"
            ))
        except Exception as e:
            send(chat_id, f"❌ Error: `{str(e)[:200]}`")
        return

    if cmd in ("dl", "audio"):
        if not arg:
            send(chat_id, f"❌ Usage: `/{cmd} <url>`")
            return
        audio_only = cmd == "audio"
        action(chat_id)
        send(chat_id, "⏳ Downloading, please wait…")
        try:
            with tempfile.TemporaryDirectory() as tmp:
                path, info = download_media(arg, tmp, audio_only)
                if not path or not os.path.exists(path):
                    send(chat_id, "❌ Download failed. The site may require login or the URL is invalid.")
                    return
                size_mb = os.path.getsize(path) / 1024 / 1024
                if size_mb > 49:
                    send(chat_id, f"⚠️ File too large ({size_mb:.1f} MB). Telegram bots support up to 50 MB.\n\n🔗 {arg}")
                    return
                title = (info.get("title") or "media")[:60]
                caption = f"🎬 {title}\n\n_via TG MediaDL Bot_"
                with open(path, "rb") as f:
                    endpoint = "sendAudio" if audio_only else "sendDocument"
                    field = "audio" if audio_only else "document"
                    requests.post(f"{API}/{endpoint}",
                        data={"chat_id": chat_id, "caption": caption, "parse_mode": "Markdown"},
                        files={field: f}, timeout=55)
        except Exception as e:
            send(chat_id, f"❌ Error: `{str(e)[:250]}`")
        return


def setup_page_html(host):
    webhook_url = f"https://{host}/webhook"
    has_token = bool(TOKEN)
    rows = "".join(
        f"<tr><td><code>{v}</code></td><td>{d}</td><td class='req'>{r}</td></tr>"
        for v, d, r in ENV_VARS
    )
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{BOT_EMOJI} {BOT_NAME} Setup</title>
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#0d1117;color:#c9d1d9;min-height:100vh;padding:32px 16px}}
.wrap{{max-width:780px;margin:auto}}
header{{text-align:center;padding:32px 0 24px}}
header h1{{font-size:2.2rem;color:#f0f6fc;margin-bottom:8px}}
header p{{color:#8b949e;font-size:1.05rem}}
.steps{{display:flex;flex-direction:column;gap:20px;margin-top:24px}}
.card{{background:#161b22;border:1px solid #30363d;border-radius:12px;padding:28px}}
.card h2{{font-size:1rem;color:#8b949e;font-weight:600;text-transform:uppercase;letter-spacing:.05em;margin-bottom:16px;display:flex;align-items:center;gap:10px}}
.step-num{{background:#1f6feb;color:#fff;border-radius:50%;width:26px;height:26px;display:inline-flex;align-items:center;justify-content:center;font-size:.8rem;font-weight:700;flex-shrink:0}}
h3{{color:#f0f6fc;font-size:1.1rem;margin-bottom:10px}}
p{{color:#8b949e;line-height:1.6;margin-bottom:12px}}
.warn{{background:#2d1b00;border:1px solid #bb8009;border-radius:8px;padding:14px 16px;margin:14px 0;color:#e3b341;font-size:.9rem}}
.warn strong{{color:#ffa657}}
table{{width:100%;border-collapse:collapse;margin:16px 0;font-size:.9rem}}
th{{text-align:left;color:#8b949e;padding:8px 12px;border-bottom:1px solid #30363d;font-weight:600}}
td{{padding:10px 12px;border-bottom:1px solid #21262d;vertical-align:top}}
td:first-child{{font-family:monospace}}
.req{{color:#f85149;font-weight:600}}
.opt{{color:#3fb950}}
code{{background:#21262d;padding:2px 7px;border-radius:5px;font-family:monospace;font-size:.88rem}}
.wh-box{{background:#21262d;border:1px solid #30363d;border-radius:8px;padding:12px 16px;margin:14px 0;font-family:monospace;font-size:.9rem;word-break:break-all;color:#79c0ff}}
.btn{{display:inline-flex;align-items:center;gap:8px;padding:11px 22px;border-radius:8px;font-weight:600;font-size:.95rem;cursor:pointer;text-decoration:none;border:none;transition:.2s}}
.btn-primary{{background:#238636;color:#fff}} .btn-primary:hover{{background:#2ea043}}
.btn-secondary{{background:#21262d;color:#c9d1d9;border:1px solid #30363d}} .btn-secondary:hover{{background:#30363d}}
.btn-danger{{background:#b62324;color:#fff}} .btn-danger:hover{{background:#d1242f}}
.actions{{display:flex;flex-wrap:wrap;gap:10px;margin-top:16px}}
.status-ok{{color:#3fb950;font-weight:600}} .status-err{{color:#f85149;font-weight:600}}
#result{{margin-top:16px;padding:12px 16px;border-radius:8px;display:none}}
.result-ok{{background:#0d2818;border:1px solid #238636;color:#3fb950}}
.result-err{{background:#2d0000;border:1px solid #b62324;color:#f85149}}
footer{{text-align:center;margin-top:48px;color:#484f58;font-size:.88rem}}
footer a{{color:#58a6ff;text-decoration:none}}
.token-status{{padding:4px 10px;border-radius:12px;font-size:.8rem;font-weight:600;{'background:#0d2818;border:1px solid #238636;color:#3fb950' if has_token else 'background:#2d0000;border:1px solid #b62324;color:#f85149'}}}
</style></head>
<body><div class="wrap">
<header>
  <h1>{BOT_EMOJI} {BOT_NAME} Setup</h1>
  <p>Follow the 3 steps below to get your bot running</p>
  <p style="margin-top:8px">BOT_TOKEN status: <span class="token-status">{'✅ Configured' if has_token else '❌ Not set'}</span></p>
</header>

<div class="steps">

<!-- STEP 1 -->
<div class="card">
  <h2><span class="step-num">1</span> Add Environment Variables in Vercel</h2>
  <p>Do this <strong>first</strong>. The button below only registers the webhook — it does <em>not</em> save your token. Add env vars in Vercel so the bot can send replies.</p>
  <div class="warn">⚠️ <strong>Security:</strong> Without setting your env vars, the bot will not work. Go to your Vercel project → Settings → Environment Variables.</div>
  <table>
    <tr><th>Variable</th><th>Description</th><th>Status</th></tr>
    {rows}
  </table>
  <p style="font-size:.88rem;color:#8b949e">After adding env vars, click <strong>Redeploy</strong> in Vercel (Deployments → ⋯ → Redeploy).</p>
</div>

<!-- STEP 2 -->
<div class="card">
  <h2><span class="step-num">2</span> Register the Webhook</h2>
  <p>Click the button below to tell Telegram to forward messages to this deployment.</p>
  <div class="wh-box">🌐 {webhook_url}</div>
  <div class="actions">
    <button class="btn btn-primary" onclick="doWebhook('set')">✅ Set Webhook (start bot)</button>
    <button class="btn btn-secondary" onclick="doWebhook('info')">ℹ️ Webhook Info</button>
    <button class="btn btn-danger" onclick="doWebhook('delete')">🗑 Delete Webhook</button>
  </div>
  <div id="result"></div>
</div>

<!-- STEP 3 -->
<div class="card">
  <h2><span class="step-num">3</span> Test Your Bot</h2>
  <p>Send <code>/start</code> to your bot on Telegram. It should reply with the welcome message.</p>
  <h3>📋 Get your Telegram ID</h3>
  <p><strong>Method 1 — Use this bot:</strong> Send <code>/start</code> to your bot — it will show setup info.</p>
  <p><strong>Method 2 — @userinfobot:</strong> Open <code>@userinfobot</code> on Telegram and send any message — it replies with your user ID instantly.</p>
</div>

</div><!-- /steps -->

<footer>
  <p>{BOT_EMOJI} {BOT_NAME} · <a href="{GITHUB_REPO}" target="_blank">View on GitHub</a></p>
  <p style="margin-top:6px">Made with ❤️ by <a href="https://github.com/Lord1Egypt" target="_blank">Lord1Egypt</a></p>
</footer>
</div>

<script>
async function doWebhook(action) {{
  const el = document.getElementById('result');
  el.style.display = 'block';
  el.className = '';
  el.textContent = '⏳ Working…';
  try {{
    const r = await fetch('/setup?action=' + action);
    const data = await r.json();
    el.className = data.ok ? 'result-ok' : 'result-err';
    el.textContent = data.ok ? '✅ ' + (data.message || 'Done!') : '❌ ' + (data.message || 'Error');
  }} catch(e) {{
    el.className = 'result-err';
    el.textContent = '❌ Request failed: ' + e.message;
  }}
}}
</script>
</body></html>"""


@app.route("/", methods=["GET"])
def home():
    host = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL") or os.environ.get("VERCEL_URL") or request.host
    return setup_page_html(host)


@app.route("/setup", methods=["GET"])
def setup():
    if not TOKEN:
        return jsonify({"ok": False, "message": "BOT_TOKEN not configured. Add it in Vercel → Settings → Environment Variables, then Redeploy."})
    action_type = request.args.get("action", "set")
    host = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL") or os.environ.get("VERCEL_URL") or request.host
    webhook_url = f"https://{host}/webhook"
    try:
        if action_type == "set":
            r = requests.get(f"{API}/setWebhook", params={"url": webhook_url}, timeout=10).json()
            if r.get("ok"):
                return jsonify({"ok": True, "message": f"Webhook set to {webhook_url}"})
            return jsonify({"ok": False, "message": str(r.get("description", r))})
        elif action_type == "delete":
            r = requests.get(f"{API}/deleteWebhook", timeout=10).json()
            return jsonify({"ok": r.get("ok", False), "message": "Webhook deleted" if r.get("ok") else str(r)})
        elif action_type == "info":
            r = requests.get(f"{API}/getWebhookInfo", timeout=10).json()
            info = r.get("result", {})
            return jsonify({"ok": True, "message": f"URL: {info.get('url', 'none')} | Pending: {info.get('pending_update_count', 0)}"})
    except Exception as e:
        return jsonify({"ok": False, "message": str(e)})
    return jsonify({"ok": False, "message": "Unknown action"})


@app.route("/webhook", methods=["POST"])
def webhook():
    update = request.get_json(silent=True)
    if update:
        try:
            process(update)
        except Exception:
            pass
    return jsonify({"ok": True})


handler = app
