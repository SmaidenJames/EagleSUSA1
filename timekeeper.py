import discord
from discord.ext import commands, tasks
import logging
from dotenv import load_dotenv
import os
import json
from datetime import datetime, timedelta
import pytz

# ---------------- ENV ----------------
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
# ---------------- STATEMENTS ----------------
@bot.command()
async def speak(ctx, *, message: str):
    """
    Bot repeats your message in an embed and deletes the original command message.
    """
    try:
        await ctx.message.delete()  # Delete the user's command message
    except discord.Forbidden:
        await ctx.send("❌ I don't have permission to delete messages.")
        return

    # Create the embed
    embed = discord.Embed(
        title="A Message From SUSA Staff",
        description=f"{message}\n\nThank You For Your Attention to This Matter!\n\n***Signed,***\n**Operations Staff™**",
        color=discord.Color.blue()
    )

    await ctx.send(embed=embed)
# ---------------- CONFIG ----------------
GENERAL_SUPPORT_ROLE_ID = 1317598188886163529  # Handles General Support & Partnership
REPORT_STAFF_ROLE_ID = 1397450856865071104  # Handles Report a Staff Member

GENERAL_SUPPORT_CHANNEL_ID = 1456091482359337062
REPORT_STAFF_CHANNEL_ID = 1456091536960782470

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

# Keep track of ticket states
tickets = {}  # key: user_id, value: dict {category, stage}

# ---------------- DM HANDLING ----------------
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    # ---------------- DM Handling ----------------
    if isinstance(message.channel, discord.DMChannel):
        user_id = message.author.id

        # New ticket, ask for category
        if user_id not in tickets:
            embed = discord.Embed(
                title="👋 Hello!",
                description=(
                    "Thank you for contacting the **SUSA Support Team**.\n"
                    "A staff member will assist you shortly.\n\n"
                    "**Please select a category by typing it exactly:**\n"
                    "- General Support\n"
                    "- Partnership\n"
                    "- Report a Staff Member"
                ),
                color=discord.Color.blue()
            )
            await message.channel.send(embed=embed)
            tickets[user_id] = {"stage": "category"}
            return

        # Stage: waiting for category
        if tickets[user_id]["stage"] == "category":
            category = message.content.strip().lower()
            if category not in ["general support", "partnership", "report a staff member"]:
                await message.channel.send("❌ Invalid category. Please type one of the listed options.")
                return

            tickets[user_id]["category"] = category
            tickets[user_id]["stage"] = "issue"
            await message.channel.send(
                "✅ Thank you! Please state the issue you want assistance with."
            )
            return

        # Stage: waiting for issue
        if tickets[user_id]["stage"] == "issue":
            category = tickets[user_id]["category"]

            # Determine channel based on category
            if category in ["general support", "partnership"]:
                channel_id = GENERAL_SUPPORT_CHANNEL_ID
            else:  # report a staff member
                channel_id = REPORT_STAFF_CHANNEL_ID

            log_channel = bot.get_channel(channel_id)
            if log_channel:
                embed = discord.Embed(
                    title=f"💬 Ticket from {message.author}",
                    description=message.content,
                    color=discord.Color.green()
                )
                embed.set_footer(text=f"Category: {category.title()} | User ID: {user_id}")
                await log_channel.send(embed=embed)
                await message.channel.send("✅ Your message has been sent to the staff.")
            return

    await bot.process_commands(message)

# ---------------- STAFF COMMANDS ----------------
@bot.command()
async def reply(ctx, user_id: int, *, reply_message: str):
    """Staff reply to DM ticket"""
    member = bot.get_user(user_id)
    if not member:
        await ctx.send("❌ Invalid user ID.")
        return

    # Only staff with either role can reply
    if not any(role.id in [GENERAL_SUPPORT_ROLE_ID, REPORT_STAFF_ROLE_ID] for role in ctx.author.roles):
        await ctx.send("❌ You do not have permission to reply.")
        return

    embed = discord.Embed(
        title=f"📩 Reply from {ctx.author.display_name}",
        description=reply_message,
        color=discord.Color.blue()
    )
    await member.send(embed=embed)
    await ctx.send(f"✅ Message sent to {member}.")

@bot.command()
async def close_ticket(ctx, user_id: int):
    """Staff closes a ticket"""
    member = bot.get_user(user_id)
    if not member:
        await ctx.send("❌ Invalid user ID.")
        return

    if not any(role.id in [GENERAL_SUPPORT_ROLE_ID, REPORT_STAFF_ROLE_ID] for role in ctx.author.roles):
        await ctx.send("❌ You do not have permission to close tickets.")
        return

    embed = discord.Embed(
        title="🎟 Ticket Closed",
        description=f"Your ticket has been marked as resolved by {ctx.author.mention}.\n"
                    "If you would like to reopen it, send another message.",
        color=discord.Color.red()
    )
    await member.send(embed=embed)

    # Remove ticket from memory
    tickets.pop(user_id, None)
    await ctx.send(f"✅ Ticket for {member} closed.")
 # ---------------- DAD JOKE ----------------
import random
from discord.ext import commands

# List of 20 dad jokes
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
# Dad joke command
@bot.command()
async def dadjoke(ctx):
    joke = random.choice(DAD_JOKES)
    embed = discord.Embed(
        title="😂 Dad Joke",
        description=joke,
        color=discord.Color.purple()
    )
    await ctx.send(embed=embed)
# ----------------TIMEOUTS/KICKS/BANS ----------------
from datetime import timedelta

# Role ID allowed to perform punishments
MOD_ROLE_ID = 1320485868426891284
def is_admin(ctx):
    return any(role.id == MOD_ROLE_ID for role in ctx.author.roles)
PUNISHMENT_LOG_CHANNEL_ID = 1385292334102479038
def has_mod_role(ctx):
    """Check if the user has the allowed mod role"""
    return any(role.id == MOD_ROLE_ID for role in ctx.author.roles)

def parse_duration(time_str):
    """Parse duration string like 30m, 2h, 1d into timedelta"""
    try:
        unit = time_str[-1].lower()
        value = int(time_str[:-1])
        if value <= 0:
            return None
        if unit == "s":
            return timedelta(seconds=value)
        elif unit == "m":
            return timedelta(minutes=value)
        elif unit == "h":
            return timedelta(hours=value)
        elif unit == "d":
            return timedelta(days=value)
        else:
            return None
    except:
        return None
async def log_punishment(ctx, action_type, member: discord.Member, reason, duration=None):
    log_channel = ctx.guild.get_channel(PUNISHMENT_LOG_CHANNEL_ID)
    if not log_channel:
        print(f"Log channel with ID {PUNISHMENT_LOG_CHANNEL_ID} not found.")
        return

    embed = discord.Embed(
        title=f"{action_type}",
        color=discord.Color.red(),
        timestamp=datetime.utcnow()
    )
    embed.add_field(name="👤 Member", value=member.mention, inline=False)
    if duration:
        embed.add_field(name="⏱ Duration", value=str(duration), inline=True)
    embed.add_field(name="📄 Reason", value=reason, inline=False)
    embed.set_footer(text=f"Action taken by {ctx.author}", icon_url=ctx.author.display_avatar.url)

    await log_channel.send(embed=embed)
@bot.command()
async def timeout(ctx, member: discord.Member, duration: str, *, reason="No reason provided"):
    if not is_admin(ctx):
        await ctx.send("❌ You do not have permission.")
        return

    if member.guild_permissions.administrator:
        await ctx.send("❌ You cannot timeout an administrator.")
        return

    if ctx.guild.me.top_role <= member.top_role:
        await ctx.send("❌ My role must be higher than the target user.")
        return

    delta = parse_duration(duration)
    if not delta:
        await ctx.send("❌ Invalid time format. Use `30m`, `2h`, or `1d`.")
        return

    await member.timeout(delta, reason=reason)

    # Send confirmation to command channel
    await ctx.send(f"✅ {member.mention} has been timed out for {duration}.")

    # Log punishment
    await log_punishment(ctx, "⏱ Timeout", member, reason, duration=duration)


@bot.command()
async def kick(ctx, member: discord.Member, *, reason="No reason provided"):
    if not is_admin(ctx):
        await ctx.send("❌ You do not have permission.")
        return

    if member.guild_permissions.administrator:
        await ctx.send("❌ You cannot kick an administrator.")
        return

    if ctx.guild.me.top_role <= member.top_role:
        await ctx.send("❌ My role must be higher than the target user.")
        return

    await member.kick(reason=reason)
    await ctx.send(f"✅ {member.mention} has been kicked.")

    # Log punishment
    await log_punishment(ctx, "👢 Kick", member, reason)


@bot.command()
async def ban(ctx, member: discord.Member, *, reason="No reason provided"):
    if not is_admin(ctx):
        await ctx.send("❌ You do not have permission.")
        return

    if member.guild_permissions.administrator:
        await ctx.send("❌ You cannot ban an administrator.")
        return

    if ctx.guild.me.top_role <= member.top_role:
        await ctx.send("❌ My role must be higher than the target user.")
        return

    await member.ban(reason=reason)
    await ctx.send(f"✅ {member.mention} has been banned.")

    # Log punishment
    await log_punishment(ctx, "🔨 Ban", member, reason)

import random
from discord.ext import tasks

# ---------------- EVENTS ----------------
EVENTS_FILE = "events.json"
TIME_ZONE = "US/Eastern"  # EST

# Initialize the events file
if not os.path.exists(EVENTS_FILE):
    with open(EVENTS_FILE, "w") as f:
        json.dump([], f, indent=4)

def load_events():
    with open(EVENTS_FILE, "r") as f:
        return json.load(f)

def save_events(events):
    with open(EVENTS_FILE, "w") as f:
        json.dump(events, f, indent=4)

# ---------------- COMMANDS ----------------
@bot.command()
async def createevent(ctx, name: str, description: str, time_str: str):
    """
    Create an event. Time format: YYYY-MM-DD_HH:MM (EST)
    Example: !createevent Party "Fun party" 2025-12-31_20:00
    """
    try:
        est = pytz.timezone(TIME_ZONE)
        event_time = datetime.strptime(time_str, "%Y-%m-%d_%H:%M")
        event_time = est.localize(event_time)
    except ValueError:
        await ctx.send("❌ Invalid time format. Use `YYYY-MM-DD_HH:MM` in EST.")
        return

    events = load_events()
    events.append({
        "name": name,
        "description": description,
        "time": event_time.isoformat(),
        "creator": str(ctx.author)
    })
    save_events(events)
    await ctx.send(f"✅ Event **{name}** created for {event_time.strftime('%B %d, %Y %H:%M EST')}")

@bot.command()
async def events(ctx):
    """List all upcoming events"""
    events = load_events()
    est = pytz.timezone(TIME_ZONE)
    now = datetime.now(est)
    upcoming_events = []

    for event in events:
        event_time = datetime.fromisoformat(event["time"])
        # Remove events that are more than 1 hour past their scheduled time
        if event_time + timedelta(hours=1) < now:
            events.remove(event)
            continue
        upcoming_events.append(event)

    save_events(events)

    if not upcoming_events:
        await ctx.send("ℹ️ No upcoming events.")
        return

    embed = discord.Embed(
        title="📅 Upcoming Events",
        color=discord.Color.green()
    )
    for event in upcoming_events:
        event_time = datetime.fromisoformat(event["time"]).strftime("%B %d, %Y %H:%M EST")
        embed.add_field(
            name=f"**{event['name']}**",
            value=f"{event['description']}\n🕒 {event_time}\n👤 Created by: {event['creator']}",
            inline=False
        )

    await ctx.send(embed=embed)
# ---------------- WELCOME----------------
@bot.event
async def on_member_join(member):
    """Automatically welcome new members"""
    # ID of the channel to send welcome messages to
    WELCOME_CHANNEL_ID = 1303507479417589772 # <-- Replace with your channel ID

    channel = bot.get_channel(WELCOME_CHANNEL_ID)
    if channel is None:
        print(f"❌ Could not find channel with ID {WELCOME_CHANNEL_ID}")
        return

    # Create a nice embed welcome message
    embed = discord.Embed(
        title="👋 Welcome to the Server!",
        description=f"Hello {member.mention}, Welcome to our SUSA!\nPlease check out the rules, create your character, and enjoy your stay!",
        color=discord.Color.green()
    )
    embed.set_footer(text="SUSA Welcoming Staff")

    await channel.send(embed=embed)
# ---------------- BIRTHDAY ----------------
BIRTHDAY_ROLE_ID = 1404123257027952742
BIRTHDAY_CHANNEL_ID = 1303507479417589772

@bot.event
async def on_member_update(before, after):
    # Check if the birthday role was added
    before_roles = set(role.id for role in before.roles)
    after_roles = set(role.id for role in after.roles)

    if BIRTHDAY_ROLE_ID not in before_roles and BIRTHDAY_ROLE_ID in after_roles:
        channel = bot.get_channel(BIRTHDAY_CHANNEL_ID)
        if channel:
            embed = discord.Embed(
                title="🎉 Happy Birthday! 🎂",
                description=f"Everyone wish a very happy birthday to {after.mention}!",
                color=discord.Color.gold()
            )
            await channel.send(embed=embed)
# ---------------- EVENTS ----------------
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    if not advance_time.is_running():
        advance_time.start()
# ---------------- RUN BOT ----------------
bot.run(token, log_handler=handler, log_level=logging.DEBUG)