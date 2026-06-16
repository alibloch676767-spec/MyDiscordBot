import discord
from discord.ext import commands
from discord import app_commands
import asyncio
import yt_dlp
import os

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="$", intents=intents, help_command=None)

# --- Music & Command Setup ---
YTDL_OPTIONS = {'format': 'bestaudio/best', 'noplaylist': True, 'quiet': True, 'default_search': 'auto'}
FFMPEG_OPTIONS = {'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5', 'options': '-vn'}
ytdl = yt_dlp.YoutubeDL(YTDL_OPTIONS)

# --- SLASH & PREFIX PURGE COMMAND (Dono) ---
# Slash Command
@bot.tree.command(name="purge", description="Delete messages")
@app_commands.checks.has_permissions(manage_messages=True)
async def purge_slash(interaction: discord.Interaction, amount: int):
    deleted = await interaction.channel.purge(limit=amount)
    await interaction.response.send_message(f"✅ {len(deleted)} messages delete kar diye.", ephemeral=True)

# Prefix Command
@bot.command(name="purge")
@commands.has_permissions(manage_messages=True)
async def purge_prefix(ctx, amount: int):
    deleted = await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"✅ {len(deleted)-1} messages delete kar diye.", delete_after=3)

# --- MUSIC COMMAND ---
@bot.tree.command(name="play", description="Play music")
async def play_slash(interaction: discord.Interaction, song: str):
    await interaction.response.defer()
    if not interaction.user.voice:
        return await interaction.followup.send("Voice channel mein aao!")
    
    vc = interaction.guild.voice_client
    if vc is None: vc = await interaction.user.voice.channel.connect()
    else: await vc.move_to(interaction.user.voice.channel)

    loop = asyncio.get_event_loop()
    data = await loop.run_in_executor(None, lambda: ytdl.extract_info(f"ytsearch:{song}", download=False))
    info = data['entries'][0]
    
    vc.play(discord.FFmpegPCMAudio(info['url'], **FFMPEG_OPTIONS))
    await interaction.followup.send(f"Playing: {info['title']}")

# --- ON READY ---
@bot.event
async def on_ready():
    await bot.tree.sync(guild=discord.Object(id=1329422140361015348))
    print(f"Bot is ready: {bot.user}")

my_secret = os.environ.get('DISCORD_TOKEN')
bot.run(my_secret)