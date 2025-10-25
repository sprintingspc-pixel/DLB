import os
import discord
from discord.ext import commands
import pandas as pd

# === CONFIG ===
TOKEN = os.getenv("TOKEN")
CSV_FILE = "routes.csv"
CHANNEL_ID = 1430777251779317914

# === BOT SETUP ===
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

df = pd.read_csv(CSV_FILE)

# === START BUTTON MESSAGE ===
async def send_start_button():
    await bot.wait_until_ready()
    channel = bot.get_channel(CHANNEL_ID)
    if channel is None:
        print("❌ Channel not found. Check CHANNEL_ID.")
        return

    view = discord.ui.View(timeout=None)
    start_btn = discord.ui.Button(label="Start", style=discord.ButtonStyle.success)

    async def start_callback(inter):
        await inter.response.edit_message(content="👋 Welcome! Please choose a route 👇", view=await get_routes_view())

    start_btn.callback = start_callback
    view.add_item(start_btn)

    await channel.send("👋 Welcome! Click Start to begin:", view=view)

# === ROUTE DISPLAY ===
async def show_route(interaction, route_name):
    route_data = df[df["Route"] == route_name]

    if route_data.empty:
        await interaction.response.send_message(f"No data found for {route_name}.")
        return

    await interaction.response.defer()

    for i, (_, item) in enumerate(route_data.iterrows(), start=1):
        name = str(item.get("Address", "") or "").strip()
        comment = str(item.get("Comment", "") or "").strip()
        contact = str(item.get("Contact", "") or "").strip()
        location = str(item.get("Location", "") or "").strip()

        if name.lower() == "nan": name = ""
        if comment.lower() == "nan": comment = ""
        if contact.lower() == "nan": contact = ""
        if location.lower() == "nan": location = ""

        buttons = []
        if location:
            buttons.append(discord.ui.Button(label="Open Map", style=discord.ButtonStyle.link, url=location))
        if contact:
            buttons.append(discord.ui.Button(label=f"WhatsApp {contact}", style=discord.ButtonStyle.link, url=f"https://wa.me/{contact}"))

        msg_lines = [f"**{i:02d} {name}**"]
        if comment:
            msg_lines.append(f"📝 {comment}")
        if contact:
            msg_lines.append(f"☎️ {contact}")
        msg = "\n".join(msg_lines)

        rec_view = discord.ui.View()
        for b in buttons:
            rec_view.add_item(b)

        await interaction.followup.send(msg, view=rec_view)

    back_view = discord.ui.View(timeout=None)

    async def back_callback(inter):
        await inter.response.edit_message(content="👋 Welcome! Please choose a route 👇", view=await get_routes_view())

    back_button = discord.ui.Button(label="⬅️ Back to Routes", style=discord.ButtonStyle.success)
    back_button.callback = back_callback
    back_view.add_item(back_button)

    await interaction.followup.send("✅ End of route records.", view=back_view)

# === ROUTE VIEW ===
async def get_routes_view():
    view = discord.ui.View(timeout=None)
    routes = sorted(df["Route"].dropna().unique().tolist())
    for r in routes:
        btn = discord.ui.Button(label=r, style=discord.ButtonStyle.primary)

        async def route_callback(interaction, route_name=r):
            await show_route(interaction, route_name)

        btn.callback = route_callback
        view.add_item(btn)
    return view

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    print("Start button will be sent automatically to the channel.")
    await send_start_button()

bot.run(TOKEN)
