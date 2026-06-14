# ⚽ WC 2026 Predictor — Discord Bot Setup Guide

Predict scores for all 72 World Cup 2026 group stage fixtures.
Earn points. Beat your friends. All inside Discord.

---

## What you need
- A free Discord account (you already have one)
- Python 3.10+ installed on your computer/server
- ~10 minutes

---

## STEP 1 — Create the Discord Bot

1. Go to **https://discord.com/developers/applications**
2. Click **"New Application"** → name it `WC 2026 Predictor` → Create
3. Click **"Bot"** in the left sidebar
4. Click **"Add Bot"** → Yes, do it!
5. Under **"Privileged Gateway Intents"**, enable:
   - ✅ Server Members Intent
   - ✅ Message Content Intent
6. Click **"Reset Token"** → Copy the token (keep it secret!)
7. Go to **"OAuth2"** → **"URL Generator"**
8. Under SCOPES tick: ✅ `bot`  ✅ `applications.commands`
9. Under BOT PERMISSIONS tick: ✅ `Send Messages`  ✅ `Embed Links`  ✅ `Read Message History`
10. Copy the generated URL at the bottom → paste in browser → invite bot to your server


## STEP 2 — Configure the Bot

Open `bot.py` in any text editor and find this line near the top:

```python
TOKEN = os.environ.get("DISCORD_TOKEN", "PASTE_YOUR_BOT_TOKEN_HERE")
```

Replace `PASTE_YOUR_BOT_TOKEN_HERE` with the token you copied in Step 1.

> **Tip:** If you're using Railway/Render for hosting, set it as an environment
> variable called `DISCORD_TOKEN` instead of pasting it in the file.


## STEP 3 — Install & Run

Open a terminal (Command Prompt / Terminal app) in the bot folder and run:

```bash
# Install dependencies
pip install -r requirements.txt

# Start the bot
python bot.py
```

You should see:
```
⚽ WC 2026 Bot ready — 72 fixtures loaded
```

The bot must stay running to work. See "Hosting Options" below for always-on options.


## STEP 4 — Use the Bot in Discord

Tell your friends to join the server and use `/join` to register.

**All commands:**

| Command | What it does |
|---------|-------------|
| `/join` | Register to play |
| `/fixtures` | Show upcoming matches (no result yet) |
| `/fixtures group:A` | Show Group A matches |
| `/predict m1 2 1` | Predict Mexico 2–1 South Africa |
| `/mypicks` | See all your predictions + points |
| `/mypicks group:C` | Filter by group |
| `/leaderboard` | Full rankings |
| `/score` | Your points & rank |
| `/score @friend` | Check someone's score |
| `/compare @friend` | Head-to-head comparison |
| `/setresult m1 2 0` | **[Admin]** Enter the final score |
| `/help` | Show all commands |

**Admin:** Only Discord members with **"Manage Server"** permission can use `/setresult`.
Give yourself or whoever manages the group this role in Server Settings → Roles.


## Scoring

| Prediction | Points |
|-----------|--------|
| 🎯 Exact score (e.g. predicted 2–1, actual 2–1) | **3 pts** |
| ✅ Correct outcome (right winner or correctly called draw) | **1 pt** |
| ❌ Wrong | 0 pts |

Predictions are **locked once a result is entered** (can't predict after `/setresult`).


---

## Hosting Options (keep the bot online 24/7)

### Option A — Railway.app (recommended, free)
1. Go to **https://railway.app** → Login with GitHub
2. Click "New Project" → "Deploy from GitHub repo"
3. Push your bot files to a GitHub repo first, then connect it
4. Add environment variable: `DISCORD_TOKEN` = your token
5. The bot runs forever, free tier is generous

### Option B — Render.com (free)
1. Go to **https://render.com** → New → Web Service
2. Connect your GitHub repo
3. Build command: `pip install -r requirements.txt`
4. Start command: `python bot.py`
5. Add env var `DISCORD_TOKEN`

### Option C — Run locally (simplest, bot only works when PC is on)
Just run `python bot.py` in your terminal. Keep the terminal open.

### Option D — Raspberry Pi / any Linux server
```bash
# Run in background with screen
screen -S wcbot
python bot.py
# Ctrl+A then D to detach, bot keeps running
```

---

## Files

```
wc_bot/
├── bot.py           ← main bot (all logic here)
├── requirements.txt ← Python packages needed
├── README.md        ← this file
└── wc2026.db        ← SQLite database (auto-created on first run)
```

---

## FAQ

**Q: How do friends join?**
A: Invite them to the Discord server, they run `/join` — that's it.

**Q: Can I change the admin PIN?**
A: There's no PIN — it uses Discord's built-in "Manage Server" permission.
   Go to Server Settings → Roles and give the admin role to whoever will enter results.

**Q: What if I restart the bot?**
A: All data is saved in `wc2026.db`. Restarting won't lose any predictions or results.

**Q: Can I back up the data?**
A: Yes — just copy `wc2026.db` anywhere. It's a standard SQLite file.

**Q: Slash commands not showing up?**
A: Wait up to 1 hour for Discord to register them globally. Or test in a server
   where you've invited the bot with the right permissions.

**Q: I see a "Missing Permissions" error for /setresult**
A: The user needs "Manage Server" permission in the Discord server.

---

*All times shown in Malaysia Time (MYT, UTC+8)*
*Bot uses SQLite — no external database needed*
