import discord
from discord.ext import commands
from discord import app_commands
from dotenv import load_dotenv
from datetime import timedelta, datetime
import asyncio
import random
import os
import re

# ================= SETUP =================
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)
tree = bot.tree

warnings = {}
start_time = datetime.utcnow()

# ================= TIME PARSER =================
def parse_time(time_str):
    match = re.match(r"^(\d+)(s|m|h|d)$", time_str)

    if not match:
        return None

    value, unit = match.groups()
    value = int(value)

    return {
        "s": timedelta(seconds=value),
        "m": timedelta(minutes=value),
        "h": timedelta(hours=value),
        "d": timedelta(days=value)
    }[unit]

# ================= READY =================
@bot.event
async def on_ready():
    await tree.sync()
    print(f"Logged in as {bot.user}")

# =========================================================
# ================= MODERATION COMMANDS ===================
# =========================================================

@tree.command(description="Ban a member")
async def ban(interaction: discord.Interaction, member: discord.Member):
    await member.ban()
    await interaction.response.send_message(f"{member} banned.")

@tree.command(description="Kick a member")
async def kick(interaction: discord.Interaction, member: discord.Member):
    await member.kick()
    await interaction.response.send_message(f"{member} kicked.")

@tree.command(description="Warn a member")
async def warn(interaction: discord.Interaction, member: discord.Member):
    uid = str(member.id)
    warnings[uid] = warnings.get(uid, 0) + 1
    await interaction.response.send_message(
        f"{member} now has {warnings[uid]} warnings."
    )

@tree.command(description="Check warnings")
async def warnings_cmd(interaction: discord.Interaction, member: discord.Member):
    await interaction.response.send_message(
        f"{member} has {warnings.get(str(member.id),0)} warnings."
    )

@tree.command(description="Clear warnings")
async def clearwarnings(interaction: discord.Interaction, member: discord.Member):
    warnings[str(member.id)] = 0
    await interaction.response.send_message("Warnings cleared.")

@tree.command(description="Mute a member")
async def mute(interaction: discord.Interaction, member: discord.Member, time: str):
    duration = parse_time(time)

    if not duration:
        return await interaction.response.send_message(
            "Invalid format.",
            ephemeral=True
        )

    await member.timeout(duration)
    await interaction.response.send_message("Member muted.")

@tree.command(description="Unmute a member")
async def unmute(interaction: discord.Interaction, member: discord.Member):
    await member.timeout(None)
    await interaction.response.send_message("Member unmuted.")

@tree.command(description="Delete messages")
async def purge(interaction: discord.Interaction, amount: int):
    await interaction.channel.purge(limit=amount)
    await interaction.response.send_message(
        f"Deleted {amount} messages.",
        ephemeral=True
    )

@tree.command(description="Lock a channel")
async def lock(interaction: discord.Interaction):
    await interaction.channel.set_permissions(
        interaction.guild.default_role,
        send_messages=False
    )

    await interaction.response.send_message("Channel locked.")

@tree.command(description="Unlock a channel")
async def unlock(interaction: discord.Interaction):
    await interaction.channel.set_permissions(
        interaction.guild.default_role,
        send_messages=True
    )

    await interaction.response.send_message("Channel unlocked.")

@tree.command(description="Set slowmode")
async def slowmode(interaction: discord.Interaction, seconds: int):
    await interaction.channel.edit(slowmode_delay=seconds)
    await interaction.response.send_message(
        f"Slowmode set to {seconds} seconds."
    )

@tree.command(description="Turn off slowmode")
async def slowmodeoff(interaction: discord.Interaction):
    await interaction.channel.edit(slowmode_delay=0)
    await interaction.response.send_message("Slowmode disabled.")

@tree.command(description="Change nickname")
async def nickname(
    interaction: discord.Interaction,
    member: discord.Member,
    nickname: str
):
    await member.edit(nick=nickname)
    await interaction.response.send_message("Nickname changed.")

@tree.command(description="Add or remove a role")
async def role(
    interaction: discord.Interaction,
    member: discord.Member,
    role: discord.Role
):
    if role in member.roles:
        await member.remove_roles(role)
        await interaction.response.send_message("Role removed.")
    else:
        await member.add_roles(role)
        await interaction.response.send_message("Role added.")

@tree.command(description="Unban a user")
async def unban(interaction: discord.Interaction, user_id: str):
    user = await bot.fetch_user(int(user_id))
    await interaction.guild.unban(user)
    await interaction.response.send_message("User unbanned.")

@tree.command(description="Softban a user")
async def softban(interaction: discord.Interaction, member: discord.Member):
    await member.ban()
    await member.unban()
    await interaction.response.send_message("User softbanned.")

@tree.command(description="Nuke a channel")
async def nuke(interaction: discord.Interaction):
    channel = interaction.channel
    new_channel = await channel.clone()
    await channel.delete()
    await new_channel.send("💥 Channel nuked.")

# ===================================================
# ================= FUN COMMANDS ====================
# ===================================================

@tree.command(name="8ball", description="Ask the magic 8-ball")
async def eightball(interaction: discord.Interaction, question: str):
    responses = [
        "Yes",
        "No",
        "Maybe",
        "Definitely",
        "Probably not"
    ]

    await interaction.response.send_message(random.choice(responses))

@tree.command(description="Flip a coin")
async def coinflip(interaction: discord.Interaction):
    await interaction.response.send_message(
        random.choice(["Heads", "Tails"])
    )

@tree.command(description="Roll a dice")
async def roll(interaction: discord.Interaction):
    await interaction.response.send_message(
        str(random.randint(1, 6))
    )

@tree.command(description="Tell a joke")
async def joke(interaction: discord.Interaction):
    jokes = [
        "Why did the bot cross the road?",
        "Debugging: removing bugs while creating new ones.",
        "Programmers do it byte by byte."
    ]

    await interaction.response.send_message(random.choice(jokes))

@tree.command(description="Rate something")
async def rate(interaction: discord.Interaction, thing: str):
    await interaction.response.send_message(
        f"{thing} is {random.randint(1,10)}/10"
    )

@tree.command(description="Ship two users")
async def ship(
    interaction: discord.Interaction,
    user1: str,
    user2: str
):
    await interaction.response.send_message(
        f"{user1} ❤️ {user2} = {random.randint(1,100)}%"
    )

@tree.command(description="Choose between options")
async def choose(interaction: discord.Interaction, options: str):
    choices = options.split(",")
    await interaction.response.send_message(
        random.choice(choices)
    )

@tree.command(description="Reverse text")
async def reverse(interaction: discord.Interaction, text: str):
    await interaction.response.send_message(text[::-1])

@tree.command(description="Roast someone")
async def roast(interaction: discord.Interaction):
    roasts = [
        "You have the personality of airplane mode.",
        "Your brain has too many tabs open.",
        "You're proof that autocorrect fails."
    ]

    await interaction.response.send_message(random.choice(roasts))

@tree.command(description="Compliment someone")
async def compliment(interaction: discord.Interaction):
    compliments = [
        "You're awesome!",
        "You have elite vibes.",
        "You're smarter than you think."
    ]

    await interaction.response.send_message(random.choice(compliments))

@tree.command(description="IQ test")
async def iq(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"IQ: {random.randint(70,140)}"
    )

@tree.command(description="How cool are you?")
async def howcool(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"You are {random.randint(1,100)}% cool 😎"
    )

@tree.command(description="Gay rate")
async def gayrate(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"{random.randint(1,100)}% gay"
    )

@tree.command(description="Simp rate")
async def simprate(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"{random.randint(1,100)}% simp"
    )

@tree.command(description="Mock text")
async def mock(interaction: discord.Interaction, text: str):
    mocked = "".join(
        c.upper() if i % 2 == 0 else c.lower()
        for i, c in enumerate(text)
    )

    await interaction.response.send_message(mocked)

@tree.command(description="Add clap emojis")
async def clap(interaction: discord.Interaction, text: str):
    await interaction.response.send_message(
        " 👏 ".join(text.split())
    )

@tree.command(description="Emojify text")
async def emojify(interaction: discord.Interaction, text: str):
    result = " ".join(
        f":regional_indicator_{c.lower()}:"
        for c in text if c.isalpha()
    )

    await interaction.response.send_message(result)

# ===================================================
# ================= UTILITY COMMANDS ================
# ===================================================

@tree.command(description="Check ping")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"{round(bot.latency * 1000)}ms"
    )

@tree.command(description="Show uptime")
async def uptime(interaction: discord.Interaction):
    delta = datetime.utcnow() - start_time
    await interaction.response.send_message(
        f"Uptime: {delta}"
    )

@tree.command(description="Show avatar")
async def avatar(interaction: discord.Interaction, member: discord.Member):
    await interaction.response.send_message(
        member.display_avatar.url
    )

@tree.command(description="User info")
async def userinfo(interaction: discord.Interaction, member: discord.Member):
    embed = discord.Embed(title=str(member))
    embed.add_field(name="ID", value=member.id)
    embed.add_field(name="Joined", value=member.joined_at)

    await interaction.response.send_message(embed=embed)

@tree.command(description="Server stats")
async def serverstats(interaction: discord.Interaction):
    guild = interaction.guild

    await interaction.response.send_message(
        f"Members: {guild.member_count}"
    )

@tree.command(description="Bot info")
async def botinfo(interaction: discord.Interaction):
    await interaction.response.send_message(
        f"Bot Name: {bot.user}"
    )

@tree.command(description="Create a poll")
async def poll(interaction: discord.Interaction, question: str):
    await interaction.response.send_message(question)

@tree.command(description="Set a timer")
async def timer(interaction: discord.Interaction, seconds: int):
    await interaction.response.send_message(
        f"Timer started for {seconds} seconds."
    )

    await asyncio.sleep(seconds)

    await interaction.followup.send(
        f"{interaction.user.mention} Timer finished."
    )

@tree.command(description="Set a reminder")
async def remindme(
    interaction: discord.Interaction,
    time: str,
    text: str
):
    duration = parse_time(time)

    if not duration:
        return await interaction.response.send_message(
            "Invalid format."
        )

    await interaction.response.send_message(
        "Reminder set."
    )

    await asyncio.sleep(duration.total_seconds())

    await interaction.user.send(
        f"Reminder: {text}"
    )

# ===================================================
# ================= GAME COMMANDS ===================
# ===================================================

@tree.command(description="Rock paper scissors")
async def rps(interaction: discord.Interaction, choice: str):
    bot_choice = random.choice([
        "rock",
        "paper",
        "scissors"
    ])

    await interaction.response.send_message(
        f"Bot chose {bot_choice}"
    )

@tree.command(description="Guess a number")
async def guess(interaction: discord.Interaction, number: int):
    correct = random.randint(1,10)

    if number == correct:
        await interaction.response.send_message("Correct!")
    else:
        await interaction.response.send_message(
            f"Wrong! It was {correct}"
        )

@tree.command(description="Slots game")
async def slots(interaction: discord.Interaction):
    symbols = ["🍒", "🍋", "🍇"]

    result = [
        random.choice(symbols),
        random.choice(symbols),
        random.choice(symbols)
    ]

    await interaction.response.send_message(" | ".join(result))

@tree.command(description="Math game")
async def mathgame(interaction: discord.Interaction):
    a = random.randint(1,20)
    b = random.randint(1,20)

    await interaction.response.send_message(
        f"What is {a} + {b}?"
    )

# ===================================================
# ================= SERVER TOOLS ====================
# ===================================================

@tree.command(description="Create announcement")
async def announce(interaction: discord.Interaction, message: str):
    embed = discord.Embed(
        title="📢 Announcement",
        description=message
    )

    await interaction.response.send_message(embed=embed)

@tree.command(description="Create embed")
async def embed(
    interaction: discord.Interaction,
    title: str,
    description: str
):
    emb = discord.Embed(
        title=title,
        description=description
    )

    await interaction.response.send_message(embed=emb)

@tree.command(description="Create a ticket")
async def ticket(interaction: discord.Interaction):
    channel = await interaction.guild.create_text_channel(
        f"ticket-{interaction.user.name}"
    )

    await interaction.response.send_message(
        f"Ticket created: {channel.mention}"
    )

@tree.command(description="Close ticket")
async def close(interaction: discord.Interaction):
    await interaction.channel.delete()

@tree.command(description="Rename channel")
async def rename(interaction: discord.Interaction, name: str):
    await interaction.channel.edit(name=name)

    await interaction.response.send_message(
        "Channel renamed."
    )

@tree.command(description="AFK status")
async def afk(interaction: discord.Interaction, reason: str):
    await interaction.response.send_message(
        f"You are now AFK: {reason}"
    )

# ================= RUN BOT =================
bot.run(TOKEN)
