"""
⚽ WC 2026 Predictor Bot
Slash-command Discord bot for predicting World Cup 2026 match scores.
Scoring: Exact score = 3 pts | Correct outcome = 1 pt | Wrong = 0 pts
"""

import discord
from discord import app_commands
from discord.ext import commands
import aiosqlite
import asyncio
import os
from typing import Optional

# ─────────────────────────────────────────────────────────────────
#  CONFIG  — edit these two lines before running
# ─────────────────────────────────────────────────────────────────
TOKEN   = os.environ.get("DISCORD_TOKEN", "MTUxNTY3OTc2NDU4Nzc0MTI1NQ.GKWEwV.7ehVu48fRe-nHAjMT07XcRWVWDAcuEZL3UrIjs")
DB_PATH = "wc2026.db"

# ─────────────────────────────────────────────────────────────────
#  FLAGS & COLOURS
# ─────────────────────────────────────────────────────────────────
FLAGS = {
    "Mexico":"🇲🇽","South Korea":"🇰🇷","South Africa":"🇿🇦","Czechia":"🇨🇿",
    "Canada":"🇨🇦","Switzerland":"🇨🇭","Qatar":"🇶🇦","Bosnia & Herzegovina":"🇧🇦",
    "Brazil":"🇧🇷","Morocco":"🇲🇦","Scotland":"🏴󠁧󠁢󠁳󠁣󠁴󠁿","Haiti":"🇭🇹",
    "USA":"🇺🇸","Australia":"🇦🇺","Paraguay":"🇵🇾","Turkey":"🇹🇷",
    "Germany":"🇩🇪","Ecuador":"🇪🇨","Ivory Coast":"🇨🇮","Curacao":"🇨🇼",
    "Netherlands":"🇳🇱","Japan":"🇯🇵","Tunisia":"🇹🇳","Sweden":"🇸🇪",
    "Belgium":"🇧🇪","Iran":"🇮🇷","Egypt":"🇪🇬","New Zealand":"🇳🇿",
    "Spain":"🇪🇸","Uruguay":"🇺🇾","Saudi Arabia":"🇸🇦","Cape Verde":"🇨🇻",
    "France":"🇫🇷","Senegal":"🇸🇳","Norway":"🇳🇴","Iraq":"🇮🇶",
    "Argentina":"🇦🇷","Austria":"🇦🇹","Algeria":"🇩🇿","Jordan":"🇯🇴",
    "Portugal":"🇵🇹","Colombia":"🇨🇴","Uzbekistan":"🇺🇿","DR Congo":"🇨🇩",
    "England":"🏴󠁧󠁢󠁥󠁮󠁧󠁿","Croatia":"🇭🇷","Panama":"🇵🇦","Ghana":"🇬🇭",
}
GRP_CLR = {
    "A":0xC0392B,"B":0x2471A3,"C":0x1E8449,"D":0x7D3C98,
    "E":0xD35400,"F":0x0E7B73,"G":0x2C3E50,"H":0xB03A6B,
    "I":0x117A8B,"J":0x6C3483,"K":0xA93226,"L":0x1A5276,
}

# ─────────────────────────────────────────────────────────────────
#  ALL 72 GROUP STAGE FIXTURES  (MYT = UTC+8)
# ─────────────────────────────────────────────────────────────────
MATCHES = [
    # ── Group A ──────────────────────────────────────────────────
    {"id":"m1", "grp":"A","md":1,"date":"12 Jun","time":"3:00 AM", "t1":"Mexico",          "t2":"South Africa",        "venue":"Mexico City"},
    {"id":"m2", "grp":"A","md":1,"date":"12 Jun","time":"10:00 AM","t1":"South Korea",      "t2":"Czechia",             "venue":"Guadalajara"},
    {"id":"m25","grp":"A","md":2,"date":"19 Jun","time":"12:00 AM","t1":"Czechia",          "t2":"South Africa",        "venue":"Atlanta"},
    {"id":"m28","grp":"A","md":2,"date":"19 Jun","time":"9:00 AM", "t1":"Mexico",           "t2":"South Korea",         "venue":"Guadalajara"},
    {"id":"m53","grp":"A","md":3,"date":"25 Jun","time":"9:00 AM", "t1":"South Africa",     "t2":"South Korea",         "venue":"Monterrey"},
    {"id":"m54","grp":"A","md":3,"date":"25 Jun","time":"9:00 AM", "t1":"Czechia",          "t2":"Mexico",              "venue":"Mexico City"},
    # ── Group B ──────────────────────────────────────────────────
    {"id":"m3", "grp":"B","md":1,"date":"13 Jun","time":"3:00 AM", "t1":"Canada",           "t2":"Bosnia & Herzegovina","venue":"Toronto"},
    {"id":"m5", "grp":"B","md":1,"date":"14 Jun","time":"3:00 AM", "t1":"Qatar",            "t2":"Switzerland",         "venue":"San Francisco"},
    {"id":"m26","grp":"B","md":2,"date":"19 Jun","time":"3:00 AM", "t1":"Switzerland",      "t2":"Bosnia & Herzegovina","venue":"Los Angeles"},
    {"id":"m27","grp":"B","md":2,"date":"19 Jun","time":"6:00 AM", "t1":"Canada",           "t2":"Qatar",               "venue":"Vancouver"},
    {"id":"m49","grp":"B","md":3,"date":"25 Jun","time":"3:00 AM", "t1":"Switzerland",      "t2":"Canada",              "venue":"Vancouver"},
    {"id":"m50","grp":"B","md":3,"date":"25 Jun","time":"3:00 AM", "t1":"Bosnia & Herzegovina","t2":"Qatar",            "venue":"Seattle"},
    # ── Group C ──────────────────────────────────────────────────
    {"id":"m6", "grp":"C","md":1,"date":"14 Jun","time":"6:00 AM", "t1":"Brazil",           "t2":"Morocco",             "venue":"New Jersey"},
    {"id":"m7", "grp":"C","md":1,"date":"14 Jun","time":"9:00 AM", "t1":"Haiti",            "t2":"Scotland",            "venue":"Boston"},
    {"id":"m30","grp":"C","md":2,"date":"20 Jun","time":"6:00 AM", "t1":"Scotland",         "t2":"Morocco",             "venue":"Boston"},
    {"id":"m31","grp":"C","md":2,"date":"20 Jun","time":"8:30 AM", "t1":"Brazil",           "t2":"Haiti",               "venue":"Philadelphia"},
    {"id":"m51","grp":"C","md":3,"date":"25 Jun","time":"6:00 AM", "t1":"Morocco",          "t2":"Haiti",               "venue":"Atlanta"},
    {"id":"m52","grp":"C","md":3,"date":"25 Jun","time":"6:00 AM", "t1":"Scotland",         "t2":"Brazil",              "venue":"Miami"},
    # ── Group D ──────────────────────────────────────────────────
    {"id":"m4", "grp":"D","md":1,"date":"13 Jun","time":"9:00 AM", "t1":"USA",              "t2":"Paraguay",            "venue":"Los Angeles"},
    {"id":"m8", "grp":"D","md":1,"date":"14 Jun","time":"12:00 PM","t1":"Australia",        "t2":"Turkey",              "venue":"Vancouver"},
    {"id":"m29","grp":"D","md":2,"date":"20 Jun","time":"3:00 AM", "t1":"USA",              "t2":"Australia",           "venue":"Seattle"},
    {"id":"m32","grp":"D","md":2,"date":"20 Jun","time":"11:00 AM","t1":"Turkey",           "t2":"Paraguay",            "venue":"San Francisco"},
    {"id":"m59","grp":"D","md":3,"date":"26 Jun","time":"10:00 AM","t1":"Turkey",           "t2":"USA",                 "venue":"Los Angeles"},
    {"id":"m60","grp":"D","md":3,"date":"26 Jun","time":"10:00 AM","t1":"Paraguay",         "t2":"Australia",           "venue":"San Francisco"},
    # ── Group E ──────────────────────────────────────────────────
    {"id":"m9", "grp":"E","md":1,"date":"15 Jun","time":"1:00 AM", "t1":"Germany",          "t2":"Curacao",             "venue":"Houston"},
    {"id":"m10","grp":"E","md":1,"date":"15 Jun","time":"7:00 AM", "t1":"Ivory Coast",      "t2":"Ecuador",             "venue":"Philadelphia"},
    {"id":"m34","grp":"E","md":2,"date":"21 Jun","time":"4:00 AM", "t1":"Germany",          "t2":"Ivory Coast",         "venue":"Toronto"},
    {"id":"m35","grp":"E","md":2,"date":"21 Jun","time":"8:00 AM", "t1":"Ecuador",          "t2":"Curacao",             "venue":"Kansas City"},
    {"id":"m55","grp":"E","md":3,"date":"26 Jun","time":"4:00 AM", "t1":"Curacao",          "t2":"Ivory Coast",         "venue":"Philadelphia"},
    {"id":"m56","grp":"E","md":3,"date":"26 Jun","time":"4:00 AM", "t1":"Ecuador",          "t2":"Germany",             "venue":"New Jersey"},
    # ── Group F ──────────────────────────────────────────────────
    {"id":"m11","grp":"F","md":1,"date":"15 Jun","time":"4:00 AM", "t1":"Netherlands",      "t2":"Japan",               "venue":"Dallas"},
    {"id":"m12","grp":"F","md":1,"date":"15 Jun","time":"10:00 AM","t1":"Sweden",           "t2":"Tunisia",             "venue":"Monterrey"},
    {"id":"m33","grp":"F","md":2,"date":"21 Jun","time":"1:00 AM", "t1":"Netherlands",      "t2":"Sweden",              "venue":"Houston"},
    {"id":"m36","grp":"F","md":2,"date":"21 Jun","time":"12:00 PM","t1":"Tunisia",          "t2":"Japan",               "venue":"Monterrey"},
    {"id":"m57","grp":"F","md":3,"date":"26 Jun","time":"7:00 AM", "t1":"Tunisia",          "t2":"Netherlands",         "venue":"Kansas City"},
    {"id":"m58","grp":"F","md":3,"date":"26 Jun","time":"7:00 AM", "t1":"Japan",            "t2":"Sweden",              "venue":"Dallas"},
    # ── Group G ──────────────────────────────────────────────────
    {"id":"m13","grp":"G","md":1,"date":"16 Jun","time":"3:00 AM", "t1":"Belgium",          "t2":"Egypt",               "venue":"Seattle"},
    {"id":"m15","grp":"G","md":1,"date":"16 Jun","time":"9:00 AM", "t1":"Iran",             "t2":"New Zealand",         "venue":"Los Angeles"},
    {"id":"m38","grp":"G","md":2,"date":"22 Jun","time":"3:00 AM", "t1":"Belgium",          "t2":"Iran",                "venue":"Los Angeles"},
    {"id":"m40","grp":"G","md":2,"date":"22 Jun","time":"9:00 AM", "t1":"New Zealand",      "t2":"Egypt",               "venue":"Vancouver"},
    {"id":"m65","grp":"G","md":3,"date":"27 Jun","time":"9:00 AM", "t1":"Belgium",          "t2":"New Zealand",         "venue":"Seattle"},
    {"id":"m66","grp":"G","md":3,"date":"27 Jun","time":"9:00 AM", "t1":"Egypt",            "t2":"Iran",                "venue":"Los Angeles"},
    # ── Group H ──────────────────────────────────────────────────
    {"id":"m14","grp":"H","md":1,"date":"16 Jun","time":"12:00 AM","t1":"Spain",            "t2":"Cape Verde",          "venue":"Atlanta"},
    {"id":"m16","grp":"H","md":1,"date":"16 Jun","time":"6:00 AM", "t1":"Saudi Arabia",     "t2":"Uruguay",             "venue":"Miami"},
    {"id":"m37","grp":"H","md":2,"date":"22 Jun","time":"12:00 AM","t1":"Spain",            "t2":"Saudi Arabia",        "venue":"Atlanta"},
    {"id":"m39","grp":"H","md":2,"date":"22 Jun","time":"6:00 AM", "t1":"Uruguay",          "t2":"Cape Verde",          "venue":"Miami"},
    {"id":"m63","grp":"H","md":3,"date":"27 Jun","time":"6:00 AM", "t1":"Spain",            "t2":"Uruguay",             "venue":"Kansas City"},
    {"id":"m64","grp":"H","md":3,"date":"27 Jun","time":"6:00 AM", "t1":"Cape Verde",       "t2":"Saudi Arabia",        "venue":"Miami"},
    # ── Group I ──────────────────────────────────────────────────
    {"id":"m17","grp":"I","md":1,"date":"17 Jun","time":"3:00 AM", "t1":"France",           "t2":"Senegal",             "venue":"New Jersey"},
    {"id":"m18","grp":"I","md":1,"date":"17 Jun","time":"6:00 AM", "t1":"Iraq",             "t2":"Norway",              "venue":"Boston"},
    {"id":"m42","grp":"I","md":2,"date":"23 Jun","time":"5:00 AM", "t1":"France",           "t2":"Iraq",                "venue":"Philadelphia"},
    {"id":"m43","grp":"I","md":2,"date":"23 Jun","time":"8:00 AM", "t1":"Norway",           "t2":"Senegal",             "venue":"New Jersey"},
    {"id":"m61","grp":"I","md":3,"date":"27 Jun","time":"3:00 AM", "t1":"Norway",           "t2":"France",              "venue":"Boston"},
    {"id":"m62","grp":"I","md":3,"date":"27 Jun","time":"3:00 AM", "t1":"Senegal",          "t2":"Iraq",                "venue":"Toronto"},
    # ── Group J ──────────────────────────────────────────────────
    {"id":"m19","grp":"J","md":1,"date":"17 Jun","time":"9:00 AM", "t1":"Argentina",        "t2":"Algeria",             "venue":"Kansas City"},
    {"id":"m20","grp":"J","md":1,"date":"17 Jun","time":"12:00 PM","t1":"Austria",          "t2":"Jordan",              "venue":"San Francisco"},
    {"id":"m41","grp":"J","md":2,"date":"23 Jun","time":"1:00 AM", "t1":"Argentina",        "t2":"Austria",             "venue":"Dallas"},
    {"id":"m44","grp":"J","md":2,"date":"23 Jun","time":"11:00 AM","t1":"Jordan",           "t2":"Algeria",             "venue":"San Francisco"},
    {"id":"m67","grp":"J","md":3,"date":"28 Jun","time":"3:00 AM", "t1":"Argentina",        "t2":"Jordan",              "venue":"Kansas City"},
    {"id":"m68","grp":"J","md":3,"date":"28 Jun","time":"3:00 AM", "t1":"Algeria",          "t2":"Austria",             "venue":"Dallas"},
    # ── Group K ──────────────────────────────────────────────────
    {"id":"m21","grp":"K","md":1,"date":"18 Jun","time":"1:00 AM", "t1":"Portugal",         "t2":"DR Congo",            "venue":"Houston"},
    {"id":"m24","grp":"K","md":1,"date":"18 Jun","time":"10:00 AM","t1":"Uzbekistan",       "t2":"Colombia",            "venue":"Mexico City"},
    {"id":"m45","grp":"K","md":2,"date":"24 Jun","time":"1:00 AM", "t1":"Portugal",         "t2":"Uzbekistan",          "venue":"Houston"},
    {"id":"m48","grp":"K","md":2,"date":"24 Jun","time":"10:00 AM","t1":"Colombia",         "t2":"DR Congo",            "venue":"Guadalajara"},
    {"id":"m69","grp":"K","md":3,"date":"28 Jun","time":"6:00 AM", "t1":"Portugal",         "t2":"Colombia",            "venue":"Philadelphia"},
    {"id":"m70","grp":"K","md":3,"date":"28 Jun","time":"6:00 AM", "t1":"DR Congo",         "t2":"Uzbekistan",          "venue":"Atlanta"},
    # ── Group L ──────────────────────────────────────────────────
    {"id":"m22","grp":"L","md":1,"date":"18 Jun","time":"4:00 AM", "t1":"England",          "t2":"Croatia",             "venue":"Dallas"},
    {"id":"m23","grp":"L","md":1,"date":"18 Jun","time":"7:00 AM", "t1":"Ghana",            "t2":"Panama",              "venue":"Toronto"},
    {"id":"m46","grp":"L","md":2,"date":"24 Jun","time":"4:00 AM", "t1":"England",          "t2":"Ghana",               "venue":"Boston"},
    {"id":"m47","grp":"L","md":2,"date":"24 Jun","time":"7:00 AM", "t1":"Panama",           "t2":"Croatia",             "venue":"Toronto"},
    {"id":"m71","grp":"L","md":3,"date":"28 Jun","time":"9:00 AM", "t1":"England",          "t2":"Panama",              "venue":"New York/NJ"},
    {"id":"m72","grp":"L","md":3,"date":"28 Jun","time":"9:00 AM", "t1":"Croatia",          "t2":"Ghana",               "venue":"Vancouver"},
]

MATCH_MAP   = {m["id"]: m for m in MATCHES}
MATCH_IDS   = [m["id"] for m in MATCHES]
ALL_GROUPS  = "ABCDEFGHIJKL"

def f(team):  return FLAGS.get(team, "")
def fmt_match(m, show_id=True):
    prefix = f"`{m['id']:>3}` · " if show_id else ""
    return (f"{prefix}{f(m['t1'])} **{m['t1']}** vs **{m['t2']}** {f(m['t2'])}\n"
            f"        📅 {m['date']} · 🕐 {m['time']} MYT · 📍 {m['venue']}")

def calc_pts(p_t1, p_t2, r_t1, r_t2):
    if p_t1 == r_t1 and p_t2 == r_t2: return 3
    if (p_t1 - p_t2) * (r_t1 - r_t2) > 0: return 1  # same sign → same winner
    if (p_t1 == p_t2) == (r_t1 == r_t2): return 1    # both drew
    return 0

# ─────────────────────────────────────────────────────────────────
#  DATABASE
# ─────────────────────────────────────────────────────────────────
async def db_init():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.executescript("""
            CREATE TABLE IF NOT EXISTS players (
                user_id   TEXT PRIMARY KEY,
                username  TEXT NOT NULL,
                joined_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS predictions (
                user_id   TEXT NOT NULL,
                match_id  TEXT NOT NULL,
                t1_score  INTEGER NOT NULL,
                t2_score  INTEGER NOT NULL,
                updated_at INTEGER NOT NULL,
                PRIMARY KEY (user_id, match_id)
            );
            CREATE TABLE IF NOT EXISTS results (
                match_id  TEXT PRIMARY KEY,
                t1_score  INTEGER NOT NULL,
                t2_score  INTEGER NOT NULL,
                entered_at INTEGER NOT NULL
            );
        """)
        await db.commit()

async def db_get_player(user_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM players WHERE user_id=?", (user_id,)) as cur:
            return await cur.fetchone()

async def db_register(user_id: str, username: str):
    import time
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO players (user_id, username, joined_at) VALUES (?,?,?)",
            (user_id, username, int(time.time()))
        )
        await db.commit()

async def db_save_prediction(user_id: str, match_id: str, t1: int, t2: int):
    import time
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO predictions (user_id,match_id,t1_score,t2_score,updated_at)
               VALUES (?,?,?,?,?)
               ON CONFLICT(user_id,match_id) DO UPDATE SET
                 t1_score=excluded.t1_score, t2_score=excluded.t2_score,
                 updated_at=excluded.updated_at""",
            (user_id, match_id, t1, t2, int(time.time()))
        )
        await db.commit()

async def db_get_prediction(user_id: str, match_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM predictions WHERE user_id=? AND match_id=?", (user_id, match_id)
        ) as cur:
            return await cur.fetchone()

async def db_get_user_predictions(user_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM predictions WHERE user_id=? ORDER BY match_id", (user_id,)
        ) as cur:
            return await cur.fetchall()

async def db_save_result(match_id: str, t1: int, t2: int):
    import time
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            """INSERT INTO results (match_id,t1_score,t2_score,entered_at)
               VALUES (?,?,?,?)
               ON CONFLICT(match_id) DO UPDATE SET
                 t1_score=excluded.t1_score, t2_score=excluded.t2_score,
                 entered_at=excluded.entered_at""",
            (match_id, t1, t2, int(time.time()))
        )
        await db.commit()

async def db_get_result(match_id: str):
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM results WHERE match_id=?", (match_id,)) as cur:
            return await cur.fetchone()

async def db_get_all_results():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM results") as cur:
            return {row["match_id"]: row for row in await cur.fetchall()}

async def db_get_leaderboard():
    """Returns list of (user_id, username, total_pts, exact, correct, predicted)."""
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("""
            SELECT p.user_id, p.username,
                   COALESCE(SUM(CASE
                     WHEN pr.t1_score IS NOT NULL AND
                          pr.t1_score = r.t1_score AND pr.t2_score = r.t2_score THEN 3
                     WHEN pr.t1_score IS NOT NULL AND r.t1_score IS NOT NULL AND
                          ((pr.t1_score-pr.t2_score)*(r.t1_score-r.t2_score)>0 OR
                           (pr.t1_score=pr.t2_score AND r.t1_score=r.t2_score)) THEN 1
                     ELSE 0 END), 0) as total_pts,
                   COALESCE(SUM(CASE WHEN pr.t1_score=r.t1_score AND pr.t2_score=r.t2_score THEN 1 ELSE 0 END),0) as exact_count,
                   COALESCE(SUM(CASE WHEN r.t1_score IS NOT NULL AND pr.t1_score IS NOT NULL AND
                     NOT (pr.t1_score=r.t1_score AND pr.t2_score=r.t2_score) AND
                     ((pr.t1_score-pr.t2_score)*(r.t1_score-r.t2_score)>0 OR
                      (pr.t1_score=pr.t2_score AND r.t1_score=r.t2_score)) THEN 1 ELSE 0 END),0) as correct_count,
                   COUNT(pr.match_id) as predicted_count
            FROM players p
            LEFT JOIN predictions pr ON p.user_id = pr.user_id
            LEFT JOIN results r ON pr.match_id = r.match_id
            GROUP BY p.user_id
            ORDER BY total_pts DESC, exact_count DESC, predicted_count DESC
        """) as cur:
            return await cur.fetchall()

async def db_all_players():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute("SELECT * FROM players") as cur:
            return await cur.fetchall()

# ─────────────────────────────────────────────────────────────────
#  BOT SETUP
# ─────────────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True

class WCBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)
    async def setup_hook(self):
        await db_init()
        await self.tree.sync()
        print(f"⚽ WC 2026 Bot ready — {len(MATCHES)} fixtures loaded")

bot = WCBot()

# ─────────────────────────────────────────────────────────────────
#  AUTOCOMPLETE HELPERS
# ─────────────────────────────────────────────────────────────────
async def match_id_autocomplete(interaction: discord.Interaction, current: str):
    return [
        app_commands.Choice(
            name=f"{m['id']} · {m['t1']} vs {m['t2']} ({m['date']})",
            value=m["id"]
        )
        for m in MATCHES
        if current.lower() in m["id"].lower()
           or current.lower() in m["t1"].lower()
           or current.lower() in m["t2"].lower()
    ][:25]

async def group_autocomplete(interaction: discord.Interaction, current: str):
    choices = [app_commands.Choice(name=f"Group {g}", value=g)
               for g in ALL_GROUPS if current.upper() in g]
    return choices

# ─────────────────────────────────────────────────────────────────
#  /join
# ─────────────────────────────────────────────────────────────────
@bot.tree.command(name="join", description="Join the WC 2026 prediction game")
async def join(interaction: discord.Interaction):
    uid  = str(interaction.user.id)
    name = interaction.user.display_name
    existing = await db_get_player(uid)
    if existing:
        players = await db_all_players()
        await interaction.response.send_message(
            f"⚽ You're already in, **{name}**!\n"
            f"There are **{len(players)}** players in the game.\n"
            f"Use `/fixtures` to see matches and `/predict` to submit your picks.",
            ephemeral=True
        )
        return
    await db_register(uid, name)
    players = await db_all_players()
    embed = discord.Embed(
        title="⚽ Welcome to WC 2026 Predictor!",
        description=(
            f"**{name}** has joined the game!\n"
            f"There are now **{len(players)}** players.\n\n"
            f"**How to play:**\n"
            f"• Use `/fixtures` to browse all matches\n"
            f"• Use `/predict` to submit your score predictions\n"
            f"• Check `/leaderboard` to see the rankings\n\n"
            f"**Scoring:**\n"
            f"🎯 Exact score → **3 points**\n"
            f"✅ Correct outcome (W/D/L) → **1 point**\n"
            f"❌ Wrong → 0 points"
        ),
        colour=0xFFD700
    )
    await interaction.response.send_message(embed=embed)

# ─────────────────────────────────────────────────────────────────
#  /fixtures
# ─────────────────────────────────────────────────────────────────
@bot.tree.command(name="fixtures", description="Browse World Cup 2026 fixtures (MYT)")
@app_commands.describe(group="Filter by group (A–L), or leave empty for all upcoming matches")
@app_commands.autocomplete(group=group_autocomplete)
async def fixtures(interaction: discord.Interaction, group: Optional[str] = None):
    all_results = await db_get_all_results()

    if group:
        grp = group.upper()
        if grp not in ALL_GROUPS:
            await interaction.response.send_message(f"❌ Invalid group `{grp}`. Choose A–L.", ephemeral=True)
            return
        matches = [m for m in MATCHES if m["grp"] == grp]
        title = f"Group {grp} Fixtures"
        colour = GRP_CLR.get(grp, 0xFFD700)
    else:
        # Show next 15 upcoming matches without results
        matches = [m for m in MATCHES if m["id"] not in all_results][:15]
        title = "Upcoming Fixtures (no result yet)"
        colour = 0xFFD700

    if not matches:
        await interaction.response.send_message("✅ All matches in this group have results!", ephemeral=True)
        return

    embed = discord.Embed(title=f"⚽ {title}", colour=colour)
    embed.set_footer(text="All times in Malaysia Time (MYT) · Use /predict <id> to submit picks")

    current_md = None
    lines = []
    for m in matches:
        if m["md"] != current_md:
            if lines:
                embed.add_field(name=f"Matchday {current_md}", value="\n".join(lines), inline=False)
                lines = []
            current_md = m["md"]
        r = all_results.get(m["id"])
        result_str = f"  →  **{r['t1_score']}–{r['t2_score']}**  ✅" if r else ""
        lines.append(
            f"`{m['id']:>3}` {f(m['t1'])} **{m['t1']}** vs **{m['t2']}** {f(m['t2'])}{result_str}\n"
            f"      📅 {m['date']}  🕐 {m['time']} MYT  📍 {m['venue']}"
        )
    if lines:
        embed.add_field(name=f"Matchday {current_md}", value="\n".join(lines), inline=False)

    await interaction.response.send_message(embed=embed)

# ─────────────────────────────────────────────────────────────────
#  /predict
# ─────────────────────────────────────────────────────────────────
@bot.tree.command(name="predict", description="Submit your score prediction for a match")
@app_commands.describe(
    match_id="Match ID — type team name or match number to search",
    team1_score="Goals scored by the first team",
    team2_score="Goals scored by the second team"
)
@app_commands.autocomplete(match_id=match_id_autocomplete)
async def predict(interaction: discord.Interaction, match_id: str,
                  team1_score: int, team2_score: int):
    uid  = str(interaction.user.id)
    name = interaction.user.display_name

    player = await db_get_player(uid)
    if not player:
        await interaction.response.send_message(
            "❌ You haven't joined yet! Run `/join` first.", ephemeral=True)
        return

    match_id = match_id.lower().strip()
    m = MATCH_MAP.get(match_id)
    if not m:
        await interaction.response.send_message(
            f"❌ Match `{match_id}` not found. Use `/fixtures` to see match IDs.", ephemeral=True)
        return

    if team1_score < 0 or team2_score < 0:
        await interaction.response.send_message("❌ Scores can't be negative.", ephemeral=True)
        return
    if team1_score > 30 or team2_score > 30:
        await interaction.response.send_message("❌ That's not a football score...", ephemeral=True)
        return

    result = await db_get_result(match_id)
    if result:
        await interaction.response.send_message(
            f"⏰ **{m['t1']} vs {m['t2']}** has already finished "
            f"({result['t1_score']}–{result['t2_score']}). Predictions are locked.", ephemeral=True)
        return

    existing = await db_get_prediction(uid, match_id)
    await db_save_prediction(uid, match_id, team1_score, team2_score)

    gc = GRP_CLR.get(m["grp"], 0xFFD700)
    embed = discord.Embed(colour=gc)
    action = "Updated" if existing else "Saved"

    outcome = "🏆 Win" if team1_score > team2_score else "🤝 Draw" if team1_score == team2_score else "🏆 Win"
    winner  = m["t1"] if team1_score > team2_score else (m["t2"] if team2_score > team1_score else "Draw")

    embed.add_field(
        name=f"✅ Prediction {action}!",
        value=(
            f"{f(m['t1'])} **{m['t1']}**  `{team1_score} – {team2_score}`  **{m['t2']}** {f(m['t2'])}\n"
            f"📅 {m['date']} · 🕐 {m['time']} MYT · 📍 {m['venue']}\n"
            f"Your pick: **{winner}** {'(Draw)' if winner == 'Draw' else 'wins'}"
        ),
        inline=False
    )
    if existing:
        embed.set_footer(text=f"Previous pick: {existing['t1_score']}–{existing['t2_score']}")
    await interaction.response.send_message(embed=embed)

# ─────────────────────────────────────────────────────────────────
#  /mypicks
# ─────────────────────────────────────────────────────────────────
@bot.tree.command(name="mypicks", description="View your predictions and points")
@app_commands.describe(group="Filter by group (optional)")
@app_commands.autocomplete(group=group_autocomplete)
async def mypicks(interaction: discord.Interaction, group: Optional[str] = None):
    uid  = str(interaction.user.id)
    name = interaction.user.display_name
    player = await db_get_player(uid)
    if not player:
        await interaction.response.send_message("❌ Run `/join` first!", ephemeral=True)
        return

    preds       = await db_get_user_predictions(uid)
    all_results = await db_get_all_results()

    if not preds:
        await interaction.response.send_message(
            "You haven't made any predictions yet! Use `/predict` to get started.", ephemeral=True)
        return

    pred_map = {p["match_id"]: p for p in preds}
    total_pts = exact = correct = 0
    lines = []

    for m in MATCHES:
        if group and m["grp"] != group.upper(): continue
        p = pred_map.get(m["id"])
        if not p: continue
        r = all_results.get(m["id"])
        pt_str = ""
        if r:
            pts = calc_pts(p["t1_score"], p["t2_score"], r["t1_score"], r["t2_score"])
            total_pts += pts
            if pts == 3: exact += 1; pt_str = "  🎯 +3"
            elif pts == 1: correct += 1; pt_str = "  ✅ +1"
            else: pt_str = "  ❌ +0"
            pt_str += f"  *(actual {r['t1_score']}–{r['t2_score']})*"
        lines.append(
            f"`{m['id']:>3}` {f(m['t1'])} **{m['t1']}** `{p['t1_score']}–{p['t2_score']}` "
            f"**{m['t2']}** {f(m['t2'])}{pt_str}"
        )

    if not lines:
        await interaction.response.send_message("No predictions found for that filter.", ephemeral=True)
        return

    title = f"📋 {name}'s Picks" + (f" — Group {group.upper()}" if group else "")
    embed = discord.Embed(title=title, colour=0xFFD700)
    embed.description = f"**{total_pts} pts** · {exact} exact · {correct} correct · {len(lines)} predicted"

    # Discord embed field limit = 1024 chars; chunk if needed
    chunk, chunk_lines = "", []
    for line in lines:
        if len(chunk) + len(line) + 1 > 1020:
            embed.add_field(name="\u200b", value=chunk, inline=False)
            chunk = line + "\n"
        else:
            chunk += line + "\n"
    if chunk:
        embed.add_field(name="\u200b", value=chunk, inline=False)

    await interaction.response.send_message(embed=embed, ephemeral=True)

# ─────────────────────────────────────────────────────────────────
#  /leaderboard
# ─────────────────────────────────────────────────────────────────
@bot.tree.command(name="leaderboard", description="See the current standings")
async def leaderboard(interaction: discord.Interaction):
    rows = await db_get_leaderboard()
    medals = ["🥇", "🥈", "🥉"]

    embed = discord.Embed(
        title="🏆 WC 2026 Predictor — Leaderboard",
        colour=0xFFD700
    )
    all_results = await db_get_all_results()
    embed.set_footer(text=f"Results in: {len(all_results)}/72 · Exact=3pts · Correct outcome=1pt")

    if not rows:
        embed.description = "No players yet. Run `/join` to get started!"
    else:
        lines = []
        for i, row in enumerate(rows):
            medal = medals[i] if i < 3 else f"`#{i+1}`"
            try:
                member = await interaction.guild.fetch_member(int(row["user_id"]))
                name = member.display_name
            except Exception:
                name = row["username"]
            lines.append(
                f"{medal} **{name}**  —  **{row['total_pts']} pts**  "
                f"*(🎯 {row['exact_count']} exact · ✅ {row['correct_count']} correct · "
                f"📝 {row['predicted_count']} predicted)*"
            )
        embed.description = "\n".join(lines)

    await interaction.response.send_message(embed=embed)

# ─────────────────────────────────────────────────────────────────
#  /compare
# ─────────────────────────────────────────────────────────────────
@bot.tree.command(name="compare", description="Compare your predictions head-to-head with another player")
@app_commands.describe(member="The player to compare with")
async def compare(interaction: discord.Interaction, member: discord.Member):
    my_uid    = str(interaction.user.id)
    other_uid = str(member.id)
    if my_uid == other_uid:
        await interaction.response.send_message("That's just yourself 😄", ephemeral=True)
        return

    me    = await db_get_player(my_uid)
    other = await db_get_player(other_uid)
    if not me or not other:
        await interaction.response.send_message(
            "Both players need to `/join` first.", ephemeral=True)
        return

    my_preds    = {p["match_id"]: p for p in await db_get_user_predictions(my_uid)}
    other_preds = {p["match_id"]: p for p in await db_get_user_predictions(other_uid)}
    all_results = await db_get_all_results()

    common = set(my_preds) & set(other_preds)
    if not common:
        await interaction.response.send_message("No matches in common yet!", ephemeral=True)
        return

    lines = []
    my_pts = other_pts = 0
    for mid in sorted(common):
        m  = MATCH_MAP.get(mid)
        mp = my_preds[mid]
        op = other_preds[mid]
        r  = all_results.get(mid)
        my_s    = f"{mp['t1_score']}–{mp['t2_score']}"
        other_s = f"{op['t1_score']}–{op['t2_score']}"
        same    = "🤝" if my_s == other_s else ""
        result_str = ""
        if r:
            mpt = calc_pts(mp['t1_score'], mp['t2_score'], r['t1_score'], r['t2_score'])
            opt = calc_pts(op['t1_score'], op['t2_score'], r['t1_score'], r['t2_score'])
            my_pts += mpt; other_pts += opt
            result_str = f"  →  `{r['t1_score']}–{r['t2_score']}`  **{mpt}** vs **{opt}**"
        lines.append(
            f"`{mid:>3}` {f(m['t1'])} vs {f(m['t2'])} · "
            f"**{my_s}** vs **{other_s}** {same}{result_str}"
        )

    my_name    = interaction.user.display_name
    other_name = member.display_name
    embed = discord.Embed(
        title=f"⚔️  {my_name}  vs  {other_name}",
        colour=0x7D3C98
    )
    if any(all_results.get(mid) for mid in common):
        embed.description = (
            f"**{my_name}**: {my_pts} pts  |  **{other_name}**: {other_pts} pts\n"
            f"*(from {len(common)} shared predictions)*\n\n"
        )
    else:
        embed.description = f"{len(common)} shared predictions — results pending\n\n"

    chunk = ""
    for line in lines:
        if len(chunk) + len(line) + 1 > 1020:
            embed.add_field(name="\u200b", value=chunk, inline=False)
            chunk = line + "\n"
        else:
            chunk += line + "\n"
    if chunk:
        embed.add_field(name="\u200b", value=chunk, inline=False)

    await interaction.response.send_message(embed=embed)

# ─────────────────────────────────────────────────────────────────
#  /setresult  (admin / Manage Guild permission)
# ─────────────────────────────────────────────────────────────────
@bot.tree.command(name="setresult", description="[Admin] Enter the official result for a match")
@app_commands.describe(
    match_id="Match ID",
    team1_score="Final score for team 1",
    team2_score="Final score for team 2"
)
@app_commands.autocomplete(match_id=match_id_autocomplete)
@app_commands.default_permissions(manage_guild=True)
async def setresult(interaction: discord.Interaction, match_id: str,
                    team1_score: int, team2_score: int):
    match_id = match_id.lower().strip()
    m = MATCH_MAP.get(match_id)
    if not m:
        await interaction.response.send_message(f"❌ Match `{match_id}` not found.", ephemeral=True)
        return
    if team1_score < 0 or team2_score < 0:
        await interaction.response.send_message("❌ Scores can't be negative.", ephemeral=True)
        return

    await db_save_result(match_id, team1_score, team2_score)

    # Calculate and announce points for all players
    players = await db_all_players()
    winners = []
    for p in players:
        pred = await db_get_prediction(p["user_id"], match_id)
        if not pred: continue
        pts = calc_pts(pred["t1_score"], pred["t2_score"], team1_score, team2_score)
        if pts == 3:
            winners.append((p["username"], pts, "🎯 Exact!"))
        elif pts == 1:
            winners.append((p["username"], pts, "✅ Correct"))

    gc = GRP_CLR.get(m["grp"], 0xFFD700)
    embed = discord.Embed(
        title=f"📣 Result: {m['t1']} vs {m['t2']}",
        colour=gc
    )
    winner_team = m["t1"] if team1_score > team2_score else (m["t2"] if team2_score > team1_score else None)
    outcome_str = f"**{winner_team} wins!**" if winner_team else "**It's a draw!**"
    embed.description = (
        f"{f(m['t1'])} **{m['t1']}**  `{team1_score} – {team2_score}`  **{m['t2']}** {f(m['t2'])}\n"
        f"{outcome_str}"
    )
    if winners:
        pts_lines = "\n".join(f"{tag} **{name}** +{pts} pt{'s' if pts>1 else ''}" for name, pts, tag in winners)
        embed.add_field(name="Points Earned", value=pts_lines, inline=False)
    else:
        embed.add_field(name="Points Earned", value="Nobody got this one!", inline=False)

    await interaction.response.send_message(embed=embed)

# ─────────────────────────────────────────────────────────────────
#  /score  — check any player's score
# ─────────────────────────────────────────────────────────────────
@bot.tree.command(name="score", description="Check a player's current point total")
@app_commands.describe(member="The player to check (leave empty for yourself)")
async def score(interaction: discord.Interaction, member: Optional[discord.Member] = None):
    target     = member or interaction.user
    uid        = str(target.id)
    player     = await db_get_player(uid)
    if not player:
        await interaction.response.send_message(
            f"**{target.display_name}** hasn't joined yet.", ephemeral=True)
        return

    rows       = await db_get_leaderboard()
    all_results = await db_get_all_results()
    row        = next((r for r in rows if r["user_id"] == uid), None)
    rank       = next((i+1 for i,r in enumerate(rows) if r["user_id"]==uid), "?")

    medals = {1:"🥇",2:"🥈",3:"🥉"}
    medal  = medals.get(rank, f"#{rank}")

    embed = discord.Embed(
        title=f"{medal}  {target.display_name}",
        colour=0xFFD700
    )
    embed.add_field(name="Points",    value=f"**{row['total_pts']}**",     inline=True)
    embed.add_field(name="🎯 Exact",  value=str(row['exact_count']),        inline=True)
    embed.add_field(name="✅ Correct", value=str(row['correct_count']),     inline=True)
    embed.add_field(name="📝 Picks",  value=f"{row['predicted_count']}/72", inline=True)
    embed.add_field(name="Rank",      value=f"{medal} out of {len(rows)}",  inline=True)
    embed.add_field(name="Results in",value=f"{len(all_results)}/72",       inline=True)

    await interaction.response.send_message(embed=embed)

# ─────────────────────────────────────────────────────────────────
#  /help
# ─────────────────────────────────────────────────────────────────
@bot.tree.command(name="help", description="Show all bot commands")
async def help_cmd(interaction: discord.Interaction):
    embed = discord.Embed(
        title="⚽ WC 2026 Predictor — Commands",
        colour=0xFFD700,
        description="Predict match scores, earn points, top the leaderboard!"
    )
    embed.add_field(name="🚀 Getting started", value="`/join` — Register to play", inline=False)
    embed.add_field(name="📅 Fixtures", value=(
        "`/fixtures` — Upcoming matches\n"
        "`/fixtures group:A` — Filter by group"
    ), inline=False)
    embed.add_field(name="🎯 Predictions", value=(
        "`/predict m1 2 1` — Predict Mexico 2–1 South Africa\n"
        "`/mypicks` — See all your picks & points\n"
        "`/mypicks group:C` — Filter by group"
    ), inline=False)
    embed.add_field(name="🏆 Rankings", value=(
        "`/leaderboard` — Full standings\n"
        "`/score` — Your points & rank\n"
        "`/score @friend` — Check someone else\n"
        "`/compare @friend` — Head-to-head comparison"
    ), inline=False)
    embed.add_field(name="🔐 Admin (Manage Server permission)", value=(
        "`/setresult m1 2 0` — Enter final result for match m1"
    ), inline=False)
    embed.add_field(name="📊 Scoring", value=(
        "🎯 Exact score → **3 pts**\n"
        "✅ Correct outcome (W/D/L) → **1 pt**\n"
        "❌ Wrong → **0 pts**"
    ), inline=False)
    embed.set_footer(text="All times in Malaysia Time (MYT, UTC+8)")
    await interaction.response.send_message(embed=embed, ephemeral=True)

# ─────────────────────────────────────────────────────────────────
#  RUN
# ─────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    bot.run(TOKEN)
