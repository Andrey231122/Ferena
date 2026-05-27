import discord
from discord.ext import commands
from datetime import datetime, timedelta

leave_times = {}


class AntiRejoin(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

        self.enabled = True
        self.cooldown = timedelta(minutes=10)
        self.timeout_minutes = 5
        self.punishment = "timeout"  # timeout | kick | ban

        self.log_channel_id = None

    # ---------------- LOG EMBED ----------------
    async def send_log(self, guild, member, action):
        if not self.log_channel_id:
            return

        channel = guild.get_channel(self.log_channel_id)
        if not channel:
            return

        embed = discord.Embed(
            title="Anti-Rejoin System",
            color=discord.Color.red(),
            timestamp=datetime.utcnow()
        )

        embed.add_field(name="Участник", value=f"{member.mention}", inline=False)
        embed.add_field(name="Действие", value=action, inline=False)
        embed.add_field(name="Причина", value="Флуд перезаходами", inline=False)
        embed.set_footer(text="Anti-Rejoin Protection")

        await channel.send(embed=embed)

    # ---------------- EVENTS ----------------
    @commands.Cog.listener()
    async def on_member_remove(self, member):
        if not self.enabled:
            return
        leave_times[member.id] = datetime.utcnow()

    @commands.Cog.listener()
    async def on_member_join(self, member):
        if not self.enabled:
            return

        now = datetime.utcnow()
        last_leave = leave_times.get(member.id)

        if last_leave and now - last_leave < self.cooldown:

            action_text = "ничего"

            try:
                if self.punishment == "timeout":
                    until = discord.utils.utcnow() + timedelta(minutes=self.timeout_minutes)
                    await member.timeout(until, reason="Anti rejoin spam")
                    action_text = f"тайм-аут {self.timeout_minutes} мин"

                elif self.punishment == "kick":
                    await member.kick(reason="Anti rejoin spam")
                    action_text = "кик"

                elif self.punishment == "ban":
                    await member.ban(reason="Anti rejoin spam")
                    action_text = "бан"

            except Exception as e:
                action_text = f"ошибка: {e}"

            await self.send_log(member.guild, member, action_text)

        leave_times.pop(member.id, None)

    # ---------------- COMMAND ----------------
    @discord.app_commands.command(name="antirejoin", description="Настройка анти-rejoin системы")
    async def antirejoin(
        self,
        interaction: discord.Interaction,
        action: str,
        punishment: str = None,
        log_channel: discord.TextChannel = None,
        cooldown: int = None
    ):

        if action == "enable":
            self.enabled = True

        elif action == "disable":
            self.enabled = False

        else:
            return await interaction.response.send_message(
                "Используй enable / disable",
                ephemeral=True
            )

        if punishment in ["timeout", "kick", "ban"]:
            self.punishment = punishment

        if log_channel:
            self.log_channel_id = log_channel.id

        if cooldown:
            self.cooldown = timedelta(minutes=cooldown)

        embed = discord.Embed(
            title="AntiRejoin Settings Updated",
            color=discord.Color.green()
        )

        embed.add_field(name="Статус", value="ON" if self.enabled else "OFF", inline=False)
        embed.add_field(name="Наказание", value=self.punishment, inline=False)
        embed.add_field(name="Cooldown", value=f"{self.cooldown}", inline=False)
        embed.add_field(
            name="Лог канал",
            value=log_channel.mention if log_channel else "не установлен",
            inline=False
        )

        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(bot):
    await bot.add_cog(AntiRejoin(bot))