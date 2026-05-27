import os
import discord
from discord.ext import commands

TOKEN = os.getenv("TOKEN")

intents = discord.Intents.default()
intents.members = True
intents.guilds = True
intents.message_content = True


class FerenaBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        await self.load_extension("cogs.antirejoin")
        await self.load_extension("cogs.votekick")

        try:
            synced = await self.tree.sync()
            print(f"Slash-команды: {len(synced)}")
        except Exception as e:
            print(f"Sync error: {e}")

    async def on_ready(self):
        print(f"Бот запущен как {self.user}")


bot = FerenaBot()
bot.run(TOKEN)