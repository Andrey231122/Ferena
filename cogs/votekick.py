import discord
from discord.ext import commands
from datetime import datetime, timedelta

VOTE_KICK = "kick"
VOTE_ROLE = "role"

votes = {}
active_vote_type = {}


# ================= THREAD =================

async def create_thread_if_not_exists(message, name):
    if message.thread:
        return message.thread

    return await message.create_thread(
        name=name,
        auto_archive_duration=60
    )


# ================= VOTE TYPE SELECT =================

class VoteTypeView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=60)

    @discord.ui.button(label="👤 Кик участника", style=discord.ButtonStyle.red)
    async def kick(self, interaction: discord.Interaction, button: discord.ui.Button):
        active_vote_type[interaction.guild.id] = VOTE_KICK
        await interaction.response.send_message("Выбрано: кик участника", ephemeral=True)

    @discord.ui.button(label="🛡 Роль / Админ", style=discord.ButtonStyle.blurple)
    async def role(self, interaction: discord.Interaction, button: discord.ui.Button):
        active_vote_type[interaction.guild.id] = VOTE_ROLE
        await interaction.response.send_message("Выбрано: управление ролью", ephemeral=True)


# ================= VOTE ACTIONS =================

class VoteActionsView(discord.ui.View):
    def __init__(self, target_user_id):
        super().__init__(timeout=None)
        self.target_user_id = target_user_id
        self.appeal_done = False
        self.discuss_done = False

    # -------- APPEAL --------
    @discord.ui.button(label="📩 Апелляция", style=discord.ButtonStyle.green)
    async def appeal(self, interaction: discord.Interaction, button: discord.ui.Button):

        if interaction.user.id != self.target_user_id:
            return await interaction.response.send_message(
                "Только участник может подать апелляцию",
                ephemeral=True
            )

        thread = await create_thread_if_not_exists(
            interaction.message,
            f"апелляция-{interaction.user.name}"
        )

        await interaction.response.send_message(
            f"Создана апелляция: {thread.mention}",
            ephemeral=True
        )

    # -------- DISCUSS --------
    @discord.ui.button(label="💬 Обсудить", style=discord.ButtonStyle.gray)
    async def discuss(self, interaction: discord.Interaction, button: discord.ui.Button):

        thread = await create_thread_if_not_exists(
            interaction.message,
            f"обсуждение-{self.target_user_id}"
        )

        if self.discuss_done:
            return await interaction.response.send_message(
                f"Обсуждение уже создано: {thread.mention}",
                ephemeral=True
            )

        self.discuss_done = True

        await interaction.response.send_message(
            f"Создано обсуждение: {thread.mention}",
            ephemeral=True
        )


# ================= MAIN COG =================

class VoteKick(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # -------- START --------
    @commands.hybrid_command(name="votekick")
    async def votekick(self, ctx, user: discord.Member, reason: str, hours: int = 24):

        guild_type = active_vote_type.get(ctx.guild.id, VOTE_KICK)

        embed = discord.Embed(
            title="Голосование",
            description=(
                f"Тип: {guild_type}\n"
                f"Участник: {user.mention}\n"
                f"Причина: {reason}\n"
                f"Время: {hours}h"
            ),
            color=discord.Color.orange()
        )

        vote_msg = await ctx.send(embed=embed)

        # кнопки голосов (можешь дальше подключить свою систему)
        await vote_msg.edit(view=VoteActionsView(user.id))

        votes[vote_msg.id] = {
            "user": user.id,
            "type": guild_type,
            "created": datetime.utcnow()
        }

    # -------- TYPE SELECT COMMAND --------
    @commands.hybrid_command(name="votetype")
    async def votetype(self, ctx):
        await ctx.send("Выбери тип голосования:", view=VoteTypeView())


async def setup(bot):
    await bot.add_cog(VoteKick(bot))