from flask import Flask
from threading import Thread
import os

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

TOKEN = os.getenv"1MTU4Mzg2NTI0ODcwMjUzNzc3MA.GZvnop.TKawF8uvhIo5b_UbXUoJqTUSlRO5M9yBYqx3Mg"
YOUR_ID = 1556450805694079056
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

bot = OxcyBot()

# --- COMMAND 1 ---
@bot.tree.command(name="oxcy", description="Send a message as Oxcy")
async def oxcy(interaction: discord.Interaction, message: str):
    if interaction.user.id != YOUR_ID:
        await interaction.response.send_message("only Oxcy's owner can use this!", ephemeral=True)
        return
    await interaction.response.send_message("sent!", ephemeral=True)
    await interaction.channel.send(message)

# --- COMMAND 2 ---
@bot.tree.command(name="oxcyreply", description="Reply as Oxcy to someone")
async def oxcyreply(interaction: discord.Interaction, message: str, reply_to: discord.Member):
    if interaction.user.id != YOUR_ID:
        await interaction.response.send_message("only Oxcy's owner can use this!", ephemeral=True)
        return
    await interaction.response.send_message("sent!", ephemeral=True)
    await interaction.channel.send(f"{reply_to.mention} {message}")

# --- COMMAND 3 ---
@bot.tree.command(name="oxcyreact", description="React as Oxcy to a message")
async def oxcyreact(interaction: discord.Interaction, message_link: str, emoji: str):
    if interaction.user.id != YOUR_ID:
        await interaction.response.send_message("only Oxcy's owner can use this!", ephemeral=True)
        return
    try:
        message_id = int(message_link.split("/")[-1])
        msg = await interaction.channel.fetch_message(message_id)
        await msg.add_reaction(emoji)
        await interaction.response.send_message("reacted!", ephemeral=True)
    except:
        await interaction.response.send_message("couldn't react :( make sure the link is from THIS channel", ephemeral=True)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user} - Oxcy is online!")

bot.run("TOKEN")
