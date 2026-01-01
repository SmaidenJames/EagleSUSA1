import discord
from discord.ext import commands, tasks
import logging
from dotenv import load_dotenv
import os
import json
from datetime import datetime, timedelta

# ---------------- ENV & LOGGING ----------------
load_dotenv()
token = os.getenv("DISCORD_TOKEN")

handler = logging.FileHandler(filename="discord.log", encoding="utf-8", mode="w")

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ---------------- CONFIG ----------------
CHANNEL_ID = 1402281152365989909 # official-calendar channel
ADMIN_ROLE = "Office of the National Timekeeper"
DATA_FILE = "time.json"
DAYS_PER_IRL_DAY = 52

# ---------------- DATA HANDLING ----------------
def load_time_data():
    if not os.path.exists(DATA_FILE):
        return {"date": "2030-01-01", "frozen": False}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_time_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

time_data = load_time_data()

def get_current_date():
    return datetime.fromisoformat(time_data["date"])

def set_current_date(new_date):
    time_data["date"] = new_date.isoformat()
    save_time_data(time_data)

# ---------------- HELPERS ----------------
def is_timekeeper(ctx):
    return any(role.name == ADMIN_ROLE for role in ctx.author.roles)

# ---------------- TIME LOOP ----------------
@tasks.loop(hours=24)
async def advance_time():
    if time_data["frozen"]:
        return

    new_date = get_current_date() + timedelta(days=DAYS_PER_IRL_DAY)
    set_current_date(new_date)

    channel = bot.get_channel(CHANNEL_ID)
    if channel:
        embed = discord.Embed(
            title="📅 OFFICIAL TIME NOTICE",
            color=discord.Color.blue(),
            timestamp=datetime.utcnow()
        )
        embed.add_field(
            name="In-Game Date",
            value=new_date.strftime("%B %d, %Y"),
            inline=False
        )
        embed.add_field(
            name="Time Scale",
            value="1 IRL day = 52 in-game days",
            inline=False
        )
        embed.set_footer(text="Office of the National Timekeeper")

        await channel.send(embed=embed)

# ---------------- COMMANDS ----------------
@bot.command()
async def date(ctx):
    """Show the current in-game RP date"""
    current_date = get_current_date()

    embed = discord.Embed(
        title="📅 Current In-Game Date",
        color=discord.Color.green()
    )
    embed.add_field(
        name="Date",
        value=current_date.strftime("%B %d, %Y"),
        inline=False
    )

    await ctx.send(embed=embed)

@bot.command()
async def setdate(ctx, date_str: str):
    """Set the in-game RP date"""
    try:
        new_date = datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        await ctx.send("❌ Use format: **YYYY-MM-DD**")
        return

    set_current_date(new_date)

    channel = bot.get_channel(CHANNEL_ID)
    if channel:
        embed = discord.Embed(
            title="🛠️ RP DATE UPDATED",
            color=discord.Color.orange()
        )
        embed.add_field(
            name="New Date",
            value=new_date.strftime("%B %d, %Y"),
            inline=False
        )
        embed.add_field(
            name="Set By",
            value=ctx.author.mention,
            inline=False
        )

        await channel.send(embed=embed)

@bot.command()
async def freeze(ctx):
    if not is_timekeeper(ctx):
        await ctx.send("❌ You lack authority to freeze time.")
        return

    time_data["frozen"] = True
    save_time_data(time_data)

    embed = discord.Embed(
        title="⏸️ Time Frozen",
        description="Automatic time advancement has been paused.",
        color=discord.Color.red()
    )
    await ctx.send(embed=embed)

@bot.command()
async def unfreeze(ctx):
    if not is_timekeeper(ctx):
        await ctx.send("❌ You lack authority to resume time.")
        return

    time_data["frozen"] = False
    save_time_data(time_data)

    embed = discord.Embed(
        title="▶️ Time Resumed",
        description="Automatic time advancement is active again.",
        color=discord.Color.green()
    )
    await ctx.send(embed=embed)

@bot.command()
async def fastforward(ctx, days: int):
    if not is_timekeeper(ctx):
        await ctx.send("❌ You lack authority to fast-forward time.")
        return

    new_date = get_current_date() + timedelta(days=days)
    set_current_date(new_date)

    embed = discord.Embed(
        title="⏩ Time Fast-Forwarded",
        color=discord.Color.purple()
    )
    embed.add_field(
        name="Days Advanced",
        value=str(days),
        inline=False
    )
    embed.add_field(
        name="New Date",
        value=new_date.strftime("%B %d, %Y"),
        inline=False
    )

    await ctx.send(embed=embed)
# ---------------- EVENTS ----------------
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    if not advance_time.is_running():
        advance_time.start()


# ---------------- RUN ----------------
bot.run(token, log_handler=handler, log_level=logging.DEBUG)
