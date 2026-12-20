from flask import Flask
from threading import Thread
import os
from discord import app_commands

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
import discord
from discord import app_commands
import os

TOKEN = os.getenv("TOKEN")
YOUR_ID = 1552713394937798754
GUILD_ID = 1555302369804292217

intents = discord.Intents.default()
intents.message_content = True

class OxcyBot(discord.Client):
    def __init__(self):
        super().__init__(intents=intents)
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        guild = discord.Object(id=GUILD_ID)
        self.tree.clear_commands(guild=guild)
        await self.tree.sync(guild=guild)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
        print("Oxcy commands synced!")
        async def setup_hook(self):
    guild = discord.Object(id=GUILD_ID)
    await self.tree.sync(guild=guild)
    await self.tree.sync()  # <-- THIS is the DM one

bot = OxcyBot()

# --- COMMAND 1 ---
@bot.tree.command(name="oxcy", description="Send a message as Oxcy")
async def oxcy(interaction: discord.Interaction, message: str):
    if interaction.user.id != YOUR_ID:
        await interaction.response.send_message("only Selin can use this command.", ephemeral=True)
        return
    await interaction.response.send_message("message sent!", ephemeral=True)
    await interaction.channel.send(message)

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
# --- COMMAND 2 ---
@bot.tree.command(name="oxcyreply", description="Reply as Oxcy to a message")
async def oxcyreply(interaction: discord.Interaction, message: str, message_id: str):
    if interaction.user.id != YOUR_ID:
        await interaction.response.send_message("only Selin can use this command.", ephemeral=True)
        return
    
    await interaction.response.send_message("reply sent!", ephemeral=True)

    try:
        msg = await interaction.channel.fetch_message(int(message_id))
    except:
        return

    await msg.reply(message)

# --- COMMAND 3 ---
@bot.tree.command(name="oxcyreact", description="React as Oxcy to a message")
async def oxcyreact(interaction: discord.Interaction, message_link: str, emoji: str):
    if interaction.user.id != YOUR_ID:
        await interaction.response.send_message("only Selin can use this command.", ephemeral=True)
        return
    try:
        message_id = int(message_link.split("/")[-1])
        msg = await interaction.channel.fetch_message(message_id)
        await msg.add_reaction(emoji)
        await interaction.response.send_message("reacted!", ephemeral=True)
    except:
        await interaction.response.send_message("couldn't react :( make sure the link is from THIS channel", ephemeral=True)

print("TOKEN CHECK:", len(TOKEN) if TOKEN else "NO TOKEN FOUND")
bot.run(TOKEN)
