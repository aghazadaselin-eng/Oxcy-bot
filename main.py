from flask import Flask
from threading import Thread
import os
import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo
import asyncio

# --- KEEP ALIVE (from Oxcy) ---
app = Flask('')

@app.route('/')
def home():
    return "Oxcy is online!"

def run():
    app.run(host='0.0.0.0', port=int(os.environ.get("PORT", 10000)))

def keep_alive():
    t = Thread(target=run)
    t.start()

keep_alive()

TOKEN = os.getenv("TOKEN")
YOUR_ID = 1552713394937798754
GUILD_ID = 1555302369804292217

intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True
intents.reactions = True

def get_prefix(bot, message):
    if bot.user:
        return [f"<@{bot.user.id}> ", f"<@!{bot.user.id}> "]
    return ["@Oxcy "]

class OxcyBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix=get_prefix, intents=intents, help_command=None)

    async def setup_hook(self):
        guild = discord.Object(id=GUILD_ID)
        await self.tree.sync()
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
        print("Oxcy commands synced!")

bot = OxcyBot()

# ========== OXY SLASH COMMANDS (original, untouched) ==========

# --- COMMAND 1 ---
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.allowed_installs(guilds=True, users=True)
@bot.tree.command(name="oxcy", description="Send a message as Oxcy")
async def oxcy(interaction: discord.Interaction, message: str):
    if interaction.user.id != YOUR_ID:
        await interaction.response.send_message("only Selin can use this command.", ephemeral=True)
        return
    if interaction.guild is None:
        await interaction.response.send_message(message)
        return
    await interaction.response.send_message("message sent!", ephemeral=True)
    await interaction.channel.send(message)

# --- COMMAND 2 ---
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.allowed_installs(guilds=True, users=True)
@bot.tree.command(name="oxcyreply", description="Reply as Oxcy to a message")
async def oxcyreply(interaction: discord.Interaction, message: str, message_link: str):
    if interaction.user.id != YOUR_ID:
        await interaction.response.send_message("only Selin can use this command.", ephemeral=True)
        return
    await interaction.response.defer(ephemeral=True)
    try:
        parts = message_link.strip().split("/")
        channel_id = int(parts[-2])
        message_id = int(parts[-1])
        channel = interaction.client.get_channel(channel_id) or await interaction.client.fetch_channel(channel_id)
        msg = await channel.fetch_message(message_id)
    except:
        await interaction.followup.send("couldn't find that message :(", ephemeral=True)
        return
    await msg.reply(message)
    await interaction.followup.send("reply sent!", ephemeral=True)

# --- COMMAND 3 ---
@app_commands.allowed_contexts(guilds=True, dms=True, private_channels=True)
@app_commands.allowed_installs(guilds=True, users=True)
@bot.tree.command(name="oxcyreact", description="React as Oxcy to a message")
async def oxcyreact(interaction: discord.Interaction, message_link: str, emoji: str):
    if interaction.user.id != YOUR_ID:
        await interaction.response.send_message("only Selin can use this command.", ephemeral=True)
        return
    try:
        parts = message_link.strip().split("/")
        channel_id = int(parts[-2])
        message_id = int(parts[-1])
        channel = interaction.client.get_channel(channel_id) or await interaction.client.fetch_channel(channel_id)
        msg = await channel.fetch_message(message_id)
        await msg.add_reaction(emoji)
        await interaction.response.send_message("reacted!", ephemeral=True)
    except:
        await interaction.response.send_message("couldn't react :( make sure the link is right", ephemeral=True)

# ========== OXCYMOD STUFF ==========

warns = {}
sniped_deleted = {}
sniped_edited = {}
sniped_reaction = {}
sticky = {}
user_timezones = {}

def time_ago(past):
    diff = datetime.now(timezone.utc) - past if past.tzinfo else datetime.now() - past
    secs = int(diff.total_seconds())
    if secs < 60:
        return f"{secs}s"
    if secs < 3600:
        return f"{secs//60}m"
    if secs < 86400:
        return f"{secs//3600}h"
    return f"{secs//86400}d"

def warn_embed(title, reason):
    e = discord.Embed(title=title, description=f"Reason: {reason}", color=0xff0000)
    return e

def missing_user_embed():
    return discord.Embed(title="Add a user ID or @ to use this command.", color=0xff0000)

# --- BAN / UNBAN / KICK ---

@bot.command(name="ban")
@commands.has_permissions(ban_members=True)
@commands.bot_has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member = None, *, reason="not specified"):
    if member is None:
        return await ctx.send(embed=missing_user_embed())
    await member.ban(reason=reason)
    await ctx.send("✅")

@bot.command(name="unban")
@commands.has_permissions(ban_members=True)
@commands.bot_has_permissions(ban_members=True)
async def unban(ctx, user_id: int = None):
    if user_id is None:
        return await ctx.send(embed=missing_user_embed())
    user = await bot.fetch_user(user_id)
    await ctx.guild.unban(user)
    await ctx.send("✅")

@bot.command(name="kick")
@commands.has_permissions(kick_members=True)
@commands.bot_has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member = None, *, reason="not specified"):
    if member is None:
        return await ctx.send(embed=missing_user_embed())
    await member.kick(reason=reason)
    await ctx.send("✅")

# --- WARN / UNWARN / MUTE / UNMUTE / TIMEOUT ---

@bot.command(name="warn")
@commands.has_permissions(moderate_members=True)
async def warn(ctx, member: discord.Member = None, *, reason="not specified"):
    if member is None:
        return await ctx.send(embed=missing_user_embed())
    warns.setdefault(member.id, []).append(reason)
    await ctx.send(embed=warn_embed("Warned!", reason))

@bot.command(name="unwarn")
@commands.has_permissions(moderate_members=True)
async def unwarn(ctx, member: discord.Member = None, *, reason="not specified"):
    if member is None:
        return await ctx.send(embed=missing_user_embed())
    if member.id in warns and warns[member.id]:
        warns[member.id].pop()
    await ctx.send(embed=warn_embed("Warn removed!", reason))

@bot.command(name="mute")
@commands.has_permissions(manage_roles=True)
@commands.bot_has_permissions(manage_roles=True)
async def mute(ctx, member: discord.Member = None, *, reason="not specified"):
    if member is None:
        return await ctx.send(embed=missing_user_embed())
    role = discord.utils.get(ctx.guild.roles, name="Muted")
    if not role:
        role = await ctx.guild.create_role(name="Muted", reason="Oxcy mute role")
        for ch in ctx.guild.channels:
            await ch.set_permissions(role, send_messages=False, speak=False, add_reactions=False)
    await member.add_roles(role, reason=reason)
    await ctx.send(embed=warn_embed("Muted!", reason))

@bot.command(name="unmute")
@commands.has_permissions(manage_roles=True)
async def unmute(ctx, member: discord.Member = None, *, reason="not specified"):
    if member is None:
        return await ctx.send(embed=missing_user_embed())
    role = discord.utils.get(ctx.guild.roles, name="Muted")
    if role and role in member.roles:
        await member.remove_roles(role)
    await ctx.send(embed=warn_embed("Mute removed!", reason))

@bot.command(name="timeout")
@commands.has_permissions(moderate_members=True)
@commands.bot_has_permissions(moderate_members=True)
async def timeout(ctx, member: discord.Member = None, minutes: int = 10, *, reason="not specified"):
    if member is None:
        return await ctx.send(embed=missing_user_embed())
    await member.timeout(timedelta(minutes=minutes), reason=reason)
    await ctx.send("✅")

@bot.command(name="untimeout")
@commands.has_permissions(moderate_members=True)
async def untimeout(ctx, member: discord.Member = None):
    if member is None:
        return await ctx.send(embed=missing_user_embed())
    await member.timeout(None)
    await ctx.send("✅")

@bot.command(name="warns")
async def warns_cmd(ctx, member: discord.Member = None):
    member = member or ctx.author
    w = warns.get(member.id, [])
    if not w:
        return await ctx.send("No warns")
    text = "\n".join([f"{i+1}. {r}" for i, r in enumerate(w)])
    await ctx.send(embed=discord.Embed(title=f"Warns for {member}", description=text, color=0xff0000))

# --- TIMEZONE ---

@bot.command(name="timezone", aliases=["tz"])
async def timezone_cmd(ctx, arg: str = None):
    # Ignore Oxcy herself in mentions - she is the prefix
    others = [m for m in ctx.message.mentions if m.id != bot.user.id]

    if others:
        target = others[0]
        tz_name = user_timezones.get(target.id)
        if not tz_name:
            return await ctx.send(f"{target.mention} hasn't set their timezone yet.")
        now = datetime.now(ZoneInfo(tz_name))
        e = discord.Embed(title=f"Timezone for: {target}", description=f"{now.strftime('%H:%M:%S - %d %b %Y')} ({tz_name})", color=0x2b2d31)
        return await ctx.send(embed=e)

    if arg is None:
        tz_name = user_timezones.get(ctx.author.id)
        if not tz_name:
            return await ctx.send("You haven't set your timezone yet, do: `@Oxcy timezone Asia/Baku`")
        now = datetime.now(ZoneInfo(tz_name))
        e = discord.Embed(title=f"Timezone for: {ctx.author}", description=f"{now.strftime('%H:%M:%S - %d %b %Y')} ({tz_name})", color=0x2b2d31)
        return await ctx.send(embed=e)

    try:
        ZoneInfo(arg)
    except Exception:
        return await ctx.send("Not a real timezone. Try `Asia/Baku`, `Europe/Rome`, `America/New_York`")
    user_timezones[ctx.author.id] = arg
    now = datetime.now(ZoneInfo(arg))
    e = discord.Embed(title=f"Timezone for: {ctx.author}", description=f"{now.strftime('%H:%M:%S - %d %b %Y')} ({arg})", color=0x2b2d31)
    await ctx.send(embed=e)"Timezone for: {ctx.author}",

# --- SNIPE ---

@bot.event
async def on_message_delete(message):
    if message.author.bot: return
    reply_to = None
    if message.reference and message.reference.message_id:
        try:
            replied_msg = await message.channel.fetch_message(message.reference.message_id)
            reply_to = f"Replying to {replied_msg.author.mention}: {replied_msg.content[:200]}"
        except:
            reply_to = "Replying to a deleted message"
    sniped_deleted[message.channel.id] = {
        "content": message.content, "author": message.author,
        "time": message.created_at, "attachments": [a.url for a in message.attachments],
        "reply_to": reply_to
    }

@bot.event
async def on_message_edit(before, after):
    if before.author.bot or before.content == after.content: return
    reply_to = None
    if before.reference and before.reference.message_id:
        try:
            replied_msg = await before.channel.fetch_message(before.reference.message_id)
            reply_to = f"Replying to {replied_msg.author.mention}: {replied_msg.content[:200]}"
        except:
            reply_to = "Replying to a deleted message"
    sniped_edited[before.channel.id] = {
        "before": before.content, "after": after.content,
        "author": before.author, "time": datetime.now(timezone.utc),
        "attachments": [a.url for a in before.attachments],
        "reply_to": reply_to
    }

@bot.event
async def on_reaction_remove(reaction, user):
    if user.bot: return
    sniped_reaction[reaction.message.channel.id] = {
        "emoji": str(reaction.emoji), "author": user,
        "message": reaction.message, "time": datetime.now(timezone.utc),
        "content": reaction.message.content
    }

@bot.command(name="snipe")
async def snipe(ctx):
    data = sniped_deleted.get(ctx.channel.id)
    if not data: return await ctx.send("Nothing to snipe")
    ago = time_ago(data["time"])
    body = data["content"] or "[no text]"
    if data["reply_to"]:
        body += f"\n\n{data['reply_to']}"
    e = discord.Embed(title=f"Removed {ago} ago:", description=body, color=0xff0000)
    e.set_footer(text=f"{data['author']}")
    e.set_author(name=str(data["author"]), icon_url=data["author"].display_avatar.url)
    await ctx.send(embed=e)
    if data["attachments"]:
        await ctx.send("\n".join(data["attachments"]))

@bot.command(name="editsnipe", aliases=["esnipe"])
async def editsnipe(ctx):
    data = sniped_edited.get(ctx.channel.id)
    if not data: return await ctx.send("No edited message")
    ago = time_ago(data["time"])
    body = f"**Before:** {data['before'] or '[no text]'}\n**After:** {data['after'] or '[no text]'}"
    if data["reply_to"]:
        body += f"\n\n{data['reply_to']}"
    e = discord.Embed(title=f"Removed {ago} ago:", description=body, color=0xffa500)
    e.set_footer(text=f"{data['author']}")
    e.set_author(name=str(data["author"]), icon_url=data["author"].display_avatar.url)
    await ctx.send(embed=e)
    if data["attachments"]:
        await ctx.send("\n".join(data["attachments"]))

@bot.command(name="reactionsnipe", aliases=["rsnipe"])
async def reactionsnipe(ctx):
    data = sniped_reaction.get(ctx.channel.id)
    if not data: return await ctx.send("No reactions removed")
    ago = time_ago(data["time"])
    body = f"Removed reaction: {data['emoji']}\nOn message: {data['content'] or '[no text / media]'}"
    e = discord.Embed(title=f"Removed {ago} ago:", description=body, color=0x5865f2)
    e.set_footer(text=f"{data['author']}")
    e.set_author(name=str(data["author"]), icon_url=data["author"].display_avatar.url)
    await ctx.send(embed=e)

# --- STICKY ---

@bot.command(name="sticky")
@commands.has_permissions(manage_messages=True)
async def sticky_cmd(ctx, *, text=None):
    if text is None:
        return await ctx.send(embed=discord.Embed(title="Add text to use this command.", color=0xff0000))
    sticky[ctx.channel.id] = text
    await ctx.send(f"📎 Sticky message set:\n{text}")

@bot.command(name="unsticky")
@commands.has_permissions(manage_messages=True)
async def unsticky(ctx):
    sticky.pop(ctx.channel.id, None)
    await ctx.send("📎 Sticky message removed.")

@bot.event
async def on_message(message):
    await bot.process_commands(message)
    if message.author.bot: return
    if message.channel.id in sticky:
        await asyncio.sleep(1)
        await message.channel.send(f"📎 **STICKY:** {sticky[message.channel.id]}")

@bot.event
async def on_ready():
    print(f"Oxcy logged in as {bot.user}")

print("TOKEN CHECK:", len(TOKEN) if TOKEN else "NO TOKEN FOUND")
bot.run(TOKEN)
