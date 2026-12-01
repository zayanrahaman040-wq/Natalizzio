import discord
from discord.ext import commands
from discord import app_commands
import json
import os
import datetime
import pytz

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ========== DATABASE ==========
try:
    with open("coins.json", "r") as f:
        data = json.load(f)
except:
    data = {}

def save():
    with open("coins.json", "w") as f:
        json.dump(data, f)

def get_coins(uid):
    return data.get(str(uid), 0)

def add_coins(uid, n):
    data[str(uid)] = get_coins(uid) + n
    save()

# ========== SHOP 25 COSE ==========
SHOP = [
    ("🎄 Albero di Natale", 500),
    ("🧣 Sciarpa RP", 750),
    ("🍫 Cioccolata Calda", 1000),
    ("🦌 Renna Pet", 1500),
    ("🎅 Cappello Babbo Natale", 2000),
    ("🏠 Casa Innevata", 3000),
    ("🚗 Auto Natalizia", 5000),
    ("💎 Ruolo VIP Natale", 8000),
    ("🎁 Cassa Misteriosa", 10000),
    ("⭐ Stella di Castrezzato", 12000),
    ("❄️ Effetto Neve", 15000),
    ("🎄 Albero Dorato", 18000),
    ("🦌 Slitta", 20000),
    ("🎅 Vestito Babbo Natale", 25000),
    ("🏰 Castello di Ghiaccio", 30000),
    ("🎁 5 Casse Misteriose", 35000),
    ("💰 Bonus 10k Coins", 40000),
    ("👑 Re di Natale", 50000),
    ("🔥 Ruolo LEGGENDA", 60000),
    ("🚀 Boost Server", 70000),
    ("🎄 Casa VIP", 80000),
    ("💎 Diamante RP", 85000),
    ("🏆 Campione Natale", 90000),
    ("🎅 Diventa Babbo Natale RP", 95000),
    ("💜 NITRO 1 ANNO", 100000),
]

IMAGE_URL = "https://i.imgur.com/esempio-natale.png"  # CAMBIA CON TUA IMMAGINE

# ========== CALENDARIO 25 BOTTONI ==========
class CalendarioView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        dhaka = pytz.timezone("Asia/Dhaka")
        now = datetime.datetime.now(dhaka)
        for day in range(1, 26):
            unlock = dhaka.localize(datetime.datetime(2025, 12, day, 20, 50, 0))
            disabled = now < unlock
            if disabled:
                btn = discord.ui.Button(label=f"{day:02d} 🔒", style=discord.ButtonStyle.secondary, disabled=True, custom_id=f"day_{day}")
            else:
                btn = discord.ui.Button(label=f"{day:02d} 🎄", style=discord.ButtonStyle.success, disabled=False, custom_id=f"day_{day}")
            btn.callback = self.make_callback(day)
            self.add_item(btn)

    def make_callback(self, day):
        async def cb(interaction: discord.Interaction):
            key = f"claimed_{interaction.user.id}_{day}"
            # 1 VOLTA TOCCATO = NON SI PUO PIU TOCCARE
            if data.get(key, False):
                await interaction.response.send_message(
                    f"❌ Hai già aperto la casella **{day:02d}**!\nNon puoi più toccarla.\nSolo lo **Staff** può sbloccarla con `/sblocca-casella`",
                    ephemeral=True
                )
                return
            # Segna come preso
            data[key] = True
            add_coins(interaction.user.id, 500)
            save()
            await interaction.response.send_message(
                f"🎄 **GIORNO {day:02d} - CASTREZZATO RP** 🎄\n\n"
                f"Hai aperto la casella {day}!\n"
                f"Hai ricevuto **+500 coins** 🪙\n"
                f"Saldo attuale: **{get_coins(interaction.user.id)} coins**\n\n"
                f"⚠️ Questa casella ora è **BLOCCATA** per te.\nSolo lo Staff può sbloccarla.",
                ephemeral=True
            )
        return cb

# ========== MERCATINO ==========
class ShopView(discord.ui.View):
    def __init__(self, user_id):
        super().__init__(timeout=300)
        self.user_id = user_id
        for i, (name, price) in enumerate(SHOP):
            btn = discord.ui.Button(label=f"{name} - {price}🪙", style=discord.ButtonStyle.primary, custom_id=f"shop_{i}")
            btn.callback = self.make_buy(i, name, price)
            self.add_item(btn)

    def make_buy(self, idx, name, price):
        async def cb(interaction: discord.Interaction):
            if interaction.user.id != self.user_id:
                await interaction.response.send_message("❌ Questo non è il tuo mercatino!", ephemeral=True)
                return
            coins = get_coins(interaction.user.id)
            if coins < price:
                await interaction.response.send_message(
                    f"❌ **REJECTED**\n"
                    f"Hai **{coins} coins** ma `{name}` costa **{price} coins**!\n"
                    f"Ti mancano **{price - coins} coins**.\nTorna domani ad aprire il calendario!",
                    ephemeral=True
                )
                return
            data[str(interaction.user.id)] = coins - price
            save()
            await interaction.response.send_message(
                f"✅ Hai comprato **{name}**!\nTi restano **{get_coins(interaction.user.id)} coins** 🪙",
                ephemeral=True
            )
        return cb

# ========== SELECT PRINCIPALE ==========
class MainSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="Calendario Avvento - 25 Giorni", description="Apri la casella del giorno e prendi 500 coins", emoji="🎄"),
            discord.SelectOption(label="Mercatino di Natale", description="Spendi i tuoi coins - 25 premi", emoji="🛒"),
        ]
        super().__init__(placeholder="Scegli cosa fare... 🎄", options=options, custom_id="main_select")

    async def callback(self, interaction: discord.Interaction):
        if self.values[0].startswith("Calendario"):
            embed = discord.Embed(
                title="🎄 CALENDARIO AVVENTO - CASTREZZATO RP",
                description="Ogni giorno alle **20:50 Bangladesh / 15:50 Italia** si sblocca una casella!\nPremi e prendi **500 coins**!\n\n⚠️ **ATTENZIONE:** Una volta aperta, non puoi più toccarla. Solo lo Staff può sbloccarla.",
                color=0xFF0000
            )
            embed.set_image(url=IMAGE_URL)
            await interaction.response.send_message(embed=embed, view=CalendarioView(), ephemeral=True)
        else:
            coins = get_coins(interaction.user.id)
            embed = discord.Embed(
                title="🛒 MERCATINO DI NATALE - Solo tu puoi vedere",
                description=f"Hai **{coins} 🪙**\n\n25 premi segreti!\nL'ultimo è **NITRO 1 ANNO - 100.000 coins** 💜\n\nSe non hai abbastanza coins, il bot ti rejecta!",
                color=0x00FF00
            )
            embed.set_image(url=IMAGE_URL)
            await interaction.response.send_message(embed=embed, view=ShopView(interaction.user.id), ephemeral=True)

class MainView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(MainSelect())

# ========== COMANDO /pannello-natale ==========
@bot.tree.command(name="pannello-natale", description="Spawna il pannello di Natale di Castrezzato RP")
async def pannello(interaction: discord.Interaction):
    embed = discord.Embed(
        title="🎄 CASTREZZATO RP - NATALE 2025 🎄",
        description=(
            "**BENVENUTI A CASTREZZATO RP - EDIZIONE NATALE!** ❄️\n\n"
            "Qui inizia la magia! Ogni giorno puoi aprire una casella del Calendario dell'Avvento e guadagnare **500 coins**!\n\n"
            "**COME FUNZIONA:**\n"
            "🎄 1. Scegli dal menu qui sotto\n"
            "🎄 2. Apri la casella del giorno alle 20:50 Bangladesh / 15:50 Italia\n"
            "🎄 3. Prendi 500 coins\n"
            "🎄 4. Spendili nel Mercatino di Natale\n"
            "🎄 5. Raggiungi 100.000 coins e prendi **NITRO 1 ANNO**!\n\n"
            "**REGOLE:**\n"
            "🔒 Una casella aperta NON si può più toccare\n"
            "👑 Solo lo Staff può sbloccarla con /sblocca-casella\n"
            "🛒 25 premi nel mercatino, dal Cappello di Babbo Natale fino a NITRO!\n\n"
            "Buon Natale da Castrezzato RP! 🎅"
        ),
        color=0xFF0000
    )
    embed.set_image(url=IMAGE_URL)
    embed.set_footer(text="Castrezzato RP • Natale 2025 • 25 Giorni di Magia")
    await interaction.response.send_message(embed=embed, view=MainView())

# ========== COMANDO STAFF SBLOCCA ==========
@bot.tree.command(name="sblocca-casella", description="Staff: Sblocca una casella per un utente")
@app_commands.describe(giorno="Quale giorno? 1-25", utente="Chi sbloccare?")
async def sblocca(interaction: discord.Interaction, giorno: int, utente: discord.Member):
    # Controllo Staff
    has_staff = False
    for role in interaction.user.roles:
        if role.name.lower() in ["staff", "admin", "owner", "fondatore", "amministratore"]:
            has_staff = True
            break
    if not has_staff and not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Solo lo **STAFF** può sbloccare!", ephemeral=True)
        return
    if giorno < 1 or giorno > 25:
        await interaction.response.send_message("Giorno deve essere 1-25!", ephemeral=True)
        return
    key = f"claimed_{utente.id}_{giorno}"
    if key in data:
        del data[key]
        save()
        await interaction.response.send_message(f"✅ Staff {interaction.user.mention} ha **SBLOCCATO** il giorno **{giorno:02d}** per {utente.mention}!\nOra può riaprirlo.", ephemeral=True)
    else:
        await interaction.response.send_message(f"Il giorno {giorno:02d} di {utente.mention} è già sbloccato.", ephemeral=True)

# ========== COMANDO VEDI COINS ==========
@bot.tree.command(name="coins", description="Vedi quanti coins hai")
async def coins_cmd(interaction: discord.Interaction):
    await interaction.response.send_message(f"Hai **{get_coins(interaction.user.id)} 🪙**", ephemeral=True)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Bot online: {bot.user}")

bot.run(TOKEN)
