import discord
from discord import app_commands
from discord.ext import tasks
from dotenv import load_dotenv
import os
import json
import pytz
from datetime import datetime, timedelta
import random

# ---------------- ENV ----------------
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.all()
intents.members = True
bot = discord.Bot(intents=intents)

# ---------------- CONFIG ----------------
GUILD_ID = 1303483308117725244  # Your server ID
DATA_FILE = "time.json"
EVENTS_FILE = "events.json"
TIME_ZONE = "US/Eastern"  # EST

# RP Time
RP_DAYS_PER_IRL_DAY = 52.14
RP_HOURS_PER_IRL_MINUTE = RP_DAYS_PER_IRL_DAY / 24 / 60
TIME_VC_CHANNEL_ID = 1402269423490044036
ADMIN_ROLE = "Partner"

# Weather & Day/Night
WEATHER_VC_ID = 1456064879017594962
DAYNIGHT_VC_ID = 1456068071944093941
WEATHER_OPTIONS = ["☀️ Sunny", "⛅ Partly Cloudy", "🌧️ Rainy", "⛈️ Stormy", "🌨️ Snowy", "🌫️ Foggy"]

# Tickets
GENERAL_SUPPORT_ROLE_ID = 1317598188886163529
REPORT_STAFF_ROLE_ID = 1397450856865071104
GENERAL_SUPPORT_CHANNEL_ID = 1456091482359337062
REPORT_STAFF_CHANNEL_ID = 1456091536960782470
tickets = {}  # user_id: {"stage": ..., "category": ...}

# Welcome & Birthday
WELCOME_CHANNEL_ID = 1303507479417589772
BIRTHDAY_ROLE_ID = 1404123257027952742
BIRTHDAY_CHANNEL_ID = 1303507479417589772

# Punishments
MOD_ROLE_ID = 1320485868426891284
PUNISHMENT_LOG_CHANNEL_ID = 1385292334102479038

# Dad jokes
DAD_JOKES = [
    "I'm reading a book about anti-gravity. It's impossible to put down!",
    "Why did the scarecrow win an award? Because he was outstanding in his field.",
    "I would tell you a joke about construction, but I'm still working on it.",
    "Why don’t skeletons fight each other? They don’t have the guts.",
    "I only know 25 letters of the alphabet. I don't know y.",
    "Why did the math book look sad? Because it had too many problems.",
    "I used to hate facial hair...but then it grew on me.",
    "I asked my dog what's two minus two. He said nothing.",
    "What do you call cheese that isn't yours? Nacho cheese.",
    "I'm on a seafood diet. I see food and I eat it.",
    "Why can't you hear a pterodactyl go to the bathroom? Because the 'P' is silent.",
    "I told my wife she was drawing her eyebrows too high. She looked surprised.",
    "I would tell you a joke about an elevator, but it's an uplifting experience.",
    "Why did the coffee file a police report? It got mugged.",
    "I told my computer I needed a break, and now it won't stop sending me Kit-Kats.",
    "Why did the tomato turn red? Because it saw the salad dressing.",
    "Why don't some couples go to the gym? Because some relationships don't work out.",
    "I wanted to be a baker, but I couldn't make enough dough.",
    "Why did the bicycle fall over? Because it was two-tired.",
    "What do you call a factory that makes good products? A satisfactory."
]

# ---------------- DATA ----------------
if not os.path.exists(DATA_FILE):
    data = {"datetime": "2030-01-01T00:00:00", "frozen": False}
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)
else:
    with open(DATA_FILE, "r") as f:
        data = json.load(f)
    if "datetime" not in data:
        data["datetime"] = "2030-01-01T00:00:00"
        with open(DATA_FILE, "w")_
