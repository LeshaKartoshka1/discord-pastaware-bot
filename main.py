import discord
from discord import app_commands
from discord.ext import commands
from discord import ui, ButtonStyle
import os
from dotenv import load_dotenv

load_dotenv()

# Правильная настройка интентов
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

# Цвета для эмбедов
EMBED_COLOR = 0x00ff00

class PersistentViewBot(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix='!', intents=intents, help_command=None)
        self.persistent_views_added = False

    async def setup_hook(self):
        if not self.persistent_views_added:
            self.add_view(TicketPanelView())
            self.add_view(VoicePanelView())
            self.add_view(ControlPanelView())
            self.persistent_views_added = True

bot = PersistentViewBot()

# Классы для панелей
class TicketPanelView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @ui.button(label="📩 Создать тикет", style=ButtonStyle.primary, custom_id="create_ticket")
    async def create_ticket(self, interaction: discord.Interaction, button: ui.Button):
        category = discord.utils.get(interaction.guild.categories, name="ТИКЕТЫ")
        if not category:
            category = await interaction.guild.create_category("ТИКЕТЫ")
        
        # Проверяем существующие тикеты
        for channel in category.channels:
            if channel.name.startswith(f"тикет-{interaction.user.display_name}"):
                await interaction.response.send_message("У вас уже есть открытый тикет!", ephemeral=True)
                return
        
        # Создаем тикет
        overwrites = {
            interaction.guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True),
            interaction.guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True)
        }
        
        ticket_channel = await category.create_text_channel(
            name=f"тикет-{interaction.user.display_name}",
            overwrites=overwrites
        )
        
        embed = discord.Embed(
            title="📩 Тикет создан",
            description=f"Привет {interaction.user.mention}! Опиши свою проблему, и администрация скоро ответит.",
            color=EMBED_COLOR
        )
        
        close_view = ui.View()
        close_view.add_item(ui.Button(label="🔒 Закрыть тикет", style=ButtonStyle.danger, custom_id=f"close_{ticket_channel.id}"))
        
        await ticket_channel.send(embed=embed, view=close_view)
        await interaction.response.send_message(f"Тикет создан: {ticket_channel.mention}", ephemeral=True)

class VoicePanelView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @ui.button(label="🎤 Создать голосовой", style=ButtonStyle.success, custom_id="create_voice")
    async def create_voice(self, interaction: discord.Interaction, button: ui.Button):
        category = discord.utils.get(interaction.guild.categories, name="ВОЙС КАНАЛЫ")
        if not category:
            category = await interaction.guild.create_category("ВОЙС КАНАЛЫ")
        
        voice_channel = await category.create_voice_channel(
            name=f"Канал {interaction.user.display_name}",
            user_limit=5
        )
        
        await interaction.response.send_message(
            f"Голосовой канал создан: {voice_channel.mention}", 
            ephemeral=True
        )

class ControlPanelView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @ui.button(label="🛠️ Управление", style=ButtonStyle.secondary, custom_id="control_panel")
    async def control_panel(self, interaction: discord.Interaction, button: ui.Button):
        embed = discord.Embed(
            title="🛠️ Панель управления",
            description="Выберите действие:",
            color=EMBED_COLOR
        )
        
        control_view = ui.View()
        control_view.add_item(ui.Button(label="📢 Отправить алерт", style=ButtonStyle.primary, custom_id="send_alert"))
        control_view.add_item(ui.Button(label="🔄 Обновить алерт", style=ButtonStyle.success, custom_id="update_alert"))
        control_view.add_item(ui.Button(label="➕ Создать канал", style=ButtonStyle.secondary, custom_id="create_channel"))
        
        await interaction.response.send_message(embed=embed, view=control_view, ephemeral=True)

# Слеш-команды
@bot.tree.command(name="send_panel", description="Отправить панель с кнопками")
@app_commands.default_permissions(administrator=True)
async def send_panel(interaction: discord.Interaction):
    """Отправляет основную панель с кнопками"""
    
    embed = discord.Embed(
        title="🎮 Панель управления сервером",
        description="Выберите нужный раздел:",
        color=EMBED_COLOR
    )
    
    view = ui.View()
    view.add_item(ui.Button(label="🎫 Тикет панель", style=ButtonStyle.primary, custom_id="ticket_panel"))
    view.add_item(ui.Button(label="🎤 Войс панель", style=ButtonStyle.success, custom_id="voice_panel"))
    view.add_item(ui.Button(label="⚙️ Управление", style=ButtonStyle.secondary, custom_id="control_panel"))
    
    await interaction.response.send_message(embed=embed, view=view)

@bot.tree.command(name="ticket_panel", description="Отправить панель тикетов")
@app_commands.default_permissions(administrator=True)
async def ticket_panel(interaction: discord.Interaction):
    """Отправляет панель для создания тикетов"""
    
    embed = discord.Embed(
        title="🎫 Система тикетов",
        description="Нажмите кнопку ниже чтобы создать тикет для связи с администрацией",
        color=EMBED_COLOR
    )
    
    view = TicketPanelView()
    await interaction.response.send_message(embed=embed, view=view)

@bot.tree.command(name="voice_panel", description="Отправить панель голосовых каналов")
@app_commands.default_permissions(administrator=True)
async def voice_panel(interaction: discord.Interaction):
    """Отправляет панель для создания голосовых каналов"""
    
    embed = discord.Embed(
        title="🎤 Голосовые каналы",
        description="Нажмите кнопку чтобы создать временный голосовой канал",
        color=EMBED_COLOR
    )
    
    view = VoicePanelView()
    await interaction.response.send_message(embed=embed, view=view)

@bot.tree.command(name="send_alert", description="Отправить алерт сообщение")
@app_commands.default_permissions(administrator=True)
async def send_alert(interaction: discord.Interaction, message: str, channel: discord.TextChannel = None):
    """Отправляет алерт сообщение"""
    
    target_channel = channel or interaction.channel
    
    embed = discord.Embed(
        title="🚨 АЛЕРТ",
        description=message,
        color=0xff0000
    )
    embed.set_footer(text="Система уведомлений")
    
    await target_channel.send(embed=embed)
    await interaction.response.send_message("Алерт отправлен!", ephemeral=True)

@bot.tree.command(name="update_alert", description="Обновить последнее алерт сообщение")
@app_commands.default_permissions(administrator=True)
async def update_alert(interaction: discord.Interaction, new_message: str):
    """Обновляет последнее алерт сообщение"""
    
    # Ищем последнее сообщение с алертом от бота
    async for message in interaction.channel.history(limit=50):
        if message.author == bot.user and message.embeds:
            embed = message.embeds[0]
            if embed.title and "АЛЕРТ" in embed.title:
                new_embed = discord.Embed(
                    title="🔄 ОБНОВЛЕННЫЙ АЛЕРТ",
                    description=new_message,
                    color=0xffff00
                )
                new_embed.set_footer(text="Обновлено системой")
                await message.edit(embed=new_embed)
                await interaction.response.send_message("Алерт обновлен!", ephemeral=True)
                return
    
    await interaction.response.send_message("Не найдено сообщение с алертом для обновления", ephemeral=True)

@bot.tree.command(name="create_channel", description="Создать новый канал")
@app_commands.default_permissions(administrator=True)
async def create_channel(interaction: discord.Interaction, name: str, channel_type: str = "text"):
    """Создает новый текстовый или голосовой канал"""
    
    channel_type = channel_type.lower()
    
    if channel_type == "text":
        channel = await interaction.guild.create_text_channel(name)
        channel_type_ru = "текстовый"
    elif channel_type == "voice":
        channel = await interaction.guild.create_voice_channel(name)
        channel_type_ru = "голосовой"
    else:
        await interaction.response.send_message("Используйте 'text' или 'voice' для типа канала", ephemeral=True)
        return
    
    await interaction.response.send_message(f"Создан {channel_type_ru} канал: {channel.mention}", ephemeral=True)

@bot.tree.command(name="setup", description="Настройка сервера (создает нужные категории)")
@app_commands.default_permissions(administrator=True)
async def setup(interaction: discord.Interaction):
    """Настраивает сервер, создавая необходимые категории"""
    
    categories = ["ТИКЕТЫ", "ВОЙС КАНАЛЫ", "АДМИНИСТРАЦИЯ"]
    created = []
    
    for category_name in categories:
        if not discord.utils.get(interaction.guild.categories, name=category_name):
            await interaction.guild.create_category(category_name)
            created.append(category_name)
    
    if created:
        await interaction.response.send_message(f"Созданы категории: {', '.join(created)}", ephemeral=True)
    else:
        await interaction.response.send_message("Все категории уже существуют", ephemeral=True)

# Обработчики кнопок
@bot.event
async def on_interaction(interaction: discord.Interaction):
    if interaction.type == discord.InteractionType.component:
        custom_id = interaction.data.get('custom_id', '')
        
        if custom_id == "ticket_panel":
            embed = discord.Embed(
                title="🎫 Система тикетов",
                description="Нажмите кнопку ниже чтобы создать тикет для связи с администрацией",
                color=EMBED_COLOR
            )
            view = TicketPanelView()
            await interaction.response.send_message(embed=embed, view=view)
        
        elif custom_id == "voice_panel":
            embed = discord.Embed(
                title="🎤 Голосовые каналы",
                description="Нажмите кнопку чтобы создать временный голосовой канал",
                color=EMBED_COLOR
            )
            view = VoicePanelView()
            await interaction.response.send_message(embed=embed, view=view)
        
        elif custom_id == "control_panel":
            embed = discord.Embed(
                title="🛠️ Панель управления",
                description="Выберите действие:",
                color=EMBED_COLOR
            )
            view = ControlPanelView()
            await interaction.response.send_message(embed=embed, view=view, ephemeral=True)
        
        elif custom_id.startswith("close_"):
            channel_id = int(custom_id.split("_")[1])
            channel = bot.get_channel(channel_id)
            if channel:
                await channel.delete()
                await interaction.response.send_message("Тикет закрыт!", ephemeral=True)

@bot.event
async def on_ready():
    print(f'Бот {bot.user} запущен!')
    try:
        synced = await bot.tree.sync()
        print(f"Синхронизировано {len(synced)} команд")
    except Exception as e:
        print(f"Ошибка синхронизации: {e}")

# Запуск бота
if __name__ == "__main__":
    token = "MTQ0Mzg1NTc1MzMxMTE2MjQ0OA.GJsfSR.kuStgtyLS4fjqtgLtllSGUvCZiQ1I-9oq6IOAw"
    if token:
        bot.run(token)
    else:
        print("Ошибка: DISCORD_TOKEN не найден в переменных окружения")