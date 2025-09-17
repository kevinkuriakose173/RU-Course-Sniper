import discord
import asyncio
from config import BOT_TOKEN
from utils.rutgers_api import fetch_all_sections

intents = discord.Intents.default()
intents.message_content = True  # allow reading commands
client = discord.Client(intents=intents)

# Prototype: store subscriptions in memory
subscriptions = {}  # {user_id: [(course, index), ...]}
last_status = {}

async def check_courses():
    global last_status
    while True:
        try:
            all_sections = fetch_all_sections()

            for sec in all_sections:
                idx = sec["index"]
                is_open = sec["openStatus"]

                # check all users watching this index
                for user_id, subs in subscriptions.items():
                    if idx in subs:
                        prev = last_status.get(idx, None)

                        # Notify if flipped from closed → open
                        if prev is False and is_open:
                            user = await client.fetch_user(user_id)
                            await user.send(
                                f"📢 **RU Locked In Alert:** "
                                f"{sec['index']}:{sec['course']} {sec['title']} "
                                f"(Index {idx}) just OPENED!"
                            )

                        # Update memory for this index
                        last_status[idx] = is_open

        except Exception as e:
            print("Error checking courses:", e)

        await asyncio.sleep(5)

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    user_id = message.author.id
    parts = message.content.strip().split()

    if not parts:
        return

    cmd = parts[0].lower()

    if cmd == "!watch":
        if len(parts) < 2:
            await message.channel.send("Usage: `!watch <index>`")
            return
        idx = parts[1]
        subscriptions.setdefault(user_id, []).append(idx)
        await message.channel.send(f"✅ You are now watching section index {idx}.")

    elif cmd == "!unwatch":
        if len(parts) < 2:
            await message.channel.send("Usage: `!unwatch <index>`")
            return
        idx = parts[1]
        if user_id in subscriptions and idx in subscriptions[user_id]:
            subscriptions[user_id].remove(idx)
            await message.channel.send(f"❌ Removed index {idx} from your watch list.")
        else:
            await message.channel.send("You are not watching that section.")

    elif cmd == "!list":
        if user_id not in subscriptions or not subscriptions[user_id]:
            await message.channel.send("📭 You are not watching any sections.")
        else:
            # Fetch live data
            all_sections = fetch_all_sections()
            section_map = {s["index"]: s for s in all_sections}

            lines = []
            for idx in subscriptions[user_id]:
                if idx in section_map:
                    
                    sec = section_map[idx]
                    status = "🟢 OPEN" if sec["openStatus"] else "🔴 CLOSED"
                    lines.append(f"Index {sec['index']}: {sec['course']} {sec['title']} → {status}")
                else:
                    lines.append(f"Index {idx}: ❓ Not found in current API results")

            sub_list = "\n".join(lines)
            await message.channel.send(f"📋 Your subscriptions:\n{sub_list}")



@client.event
async def on_ready():
    print(f"✅ {client.user} is online as RU Locked In")
    client.loop.create_task(check_courses())

client.run(BOT_TOKEN)
