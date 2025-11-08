import os
from dotenv import load_dotenv
load_dotenv()

import discord
from discord.ext import commands
import json
import os

# Load or create points data
if not os.path.exists("revpoints.json"):
    with open("revpoints.json", "w") as f:
        json.dump({}, f)

def load_points():
    with open("revpoints.json", "r") as f:
        return json.load(f)

def save_points(data):
    with open("revpoints.json", "w") as f:
        json.dump(data, f, indent=4)

points_data = load_points()
char_tracker = {}  # keeps track of characters typed before awarding points

intents = discord.Intents.all()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=discord.Intents.all())

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    user_id = str(message.author.id)
    msg_length = len(message.content)

    # Track character count
    char_tracker[user_id] = char_tracker.get(user_id, 0) + msg_length

    # Give points for every 2500 characters typed
    if char_tracker[user_id] >= 2500:
        points_data[user_id] = points_data.get(user_id, 0) + 5
        char_tracker[user_id] = 0  # reset counter
        save_points(points_data)
        await message.channel.send(f"🎉 {message.author.mention} earned **5 RevPoints**!")

    await bot.process_commands(message)

# Command: Check your RevPoints
@bot.command()
async def points(ctx, member: discord.Member = None):
    member = member or ctx.author
    user_id = str(member.id)
    current = points_data.get(user_id, 0)
    await ctx.send(f"💰 {member.mention} has **{current} RevPoints**")

# Command (Admin Only): Give RevPoints
@bot.command()
@commands.has_permissions(administrator=True)
async def give(ctx, member: discord.Member, amount: int):
    user_id = str(member.id)
    points_data[user_id] = points_data.get(user_id, 0) + amount
    save_points(points_data)
    await ctx.send(f"✅ Gave **{amount} RevPoints** to {member.mention}")

bot.run(os.getenv("TOKEN"))
