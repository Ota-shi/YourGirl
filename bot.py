import json, os, asyncio, datetime, random, hashlib
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ChatPermissions
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes, ChatMemberHandler

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
LOG_GROUP = -1003111568832
BOT_NAME = "Oishi"

def load(f, d):
    if os.path.exists(f):
        try:
            with open(f) as x: return json.load(x)
        except: return d
    return d
def save(f, data):
    with open(f, "w") as x: json.dump(data, x, indent=2)

DATA = load("data.json", {
    "propose": {"s1": None, "s2": None, "text": "She Rejected You 💔"},
    "kiss": {"s1": None, "s2": None, "text": "She Kissed You 😘"},
    "slap": {"s1": None, "s2": None, "text": "Slapped You 😂"},
    "hug": {"s1": None, "s2": None, "text": "Hugged You 🤗"},
    "call": {"p1": None, "msg2": "She Rejected Your Call 💔", "s3": None, "msg4": "She Blocked You For 5 Min 🚫"},
    "welcome": {"photo": None, "caption": "Welcome {name} to {group} ❤️", "owner": "https://t.me/owner"},
    "rules": "No rules set yet. Admin can set with /SetRules",
    "gm": None, "gn": None, "qr": None, "social": None,
    "warns": {}, "chats": [], "group_count": {},
    "coins": {}, "chat_on": {}, "story_photos": {},
    "clones": {}, "users": [], "clone_chats": {},
    "welcome_photos": {}, "photo_counter": {}, "daily_last": {},
})
def save_data(): save("data.json", DATA)
for k,v in {"clones":{},"users":[],"clone_chats":{},"coins":{},"chat_on":{},"story_photos":{},"welcome_photos":{},"photo_counter":{},"daily_last":{}}.items():
    DATA.setdefault(k,v)
DATA.setdefault("sgp", None)
DATA.setdefault("orders", {})
DATA.setdefault("order_counter", 1000)
CALL_COUNT = {}
BLOCKED = {}

async def is_admin(update):
    if update.effective_user.id == ADMIN_ID: return True
    if update.effective_chat.type == "private": return False
    try:
        m = await update.effective_chat.get_member(update.effective_user.id)
        return m.status in ["creator", "administrator"]
    except: return False
def mention(user):
    return f"@{user.username}" if user.username else f"[{user.first_name}](tg://user?id={user.id})"
def count_group(chat_id):
    DATA["group_count"][str(chat_id)] = DATA["group_count"].get(str(chat_id), 0) + 1
    save_data()
async def log_to_group(msg):
    try:
        from telegram import Bot
        b = Bot(BOT_TOKEN)
        await b.send_message(LOG_GROUP, msg, parse_mode="HTML")
    except: pass

# ---------- WELCOME PHOTOS - PER BOT, RANDOM ----------
def get_bot_key(context):
    try: return str(context.bot.id)
    except: return "main"
def get_welcome_list(context):
    return DATA.get("welcome_photos", {}).get(get_bot_key(context), {})
def get_random_welcome_photo(context):
    lst = get_welcome_list(context)
    if lst: return random.choice(list(lst.values()))
    if DATA["welcome"].get("photo"): return DATA["welcome"]["photo"]
    return WELCOME_PHOTO
async def cpset_cmd(update, context):
    if not await is_admin(update): await update.message.reply_text("❌ Only Admin!"); return
    if not update.message.reply_to_message or not update.message.reply_to_message.photo:
        await update.message.reply_text("🌷 Reply to a photo and type /cpset"); return
    key = get_bot_key(context)
    DATA["welcome_photos"].setdefault(key, {})
    DATA["photo_counter"].setdefault(key, 0)
    DATA["photo_counter"][key] += 1
    pid = DATA["photo_counter"][key]
    DATA["welcome_photos"][key][str(pid)] = update.message.reply_to_message.photo[-1].file_id
    save_data()
    await update.message.reply_text(f"✅ Welcome Photo Saved!\n🆔 ID: {pid}\nThis bot will now send random welcome photos! 🔥")
async def dpic_cmd(update, context):
    if not await is_admin(update): await update.message.reply_text("❌ Only Admin!"); return
    if not context.args:
        await update.message.reply_text("Use: /dpic <id>\nExample: /dpic 2\nSee all IDs with /plist"); return
    key = get_bot_key(context)
    pid = str(context.args[0])
    if pid in DATA.get("welcome_photos", {}).get(key, {}):
        del DATA["welcome_photos"][key][pid]; save_data()
        await update.message.reply_text(f"✅ Photo ID {pid} Removed!")
    else: await update.message.reply_text(f"❌ No photo with ID {pid}. Use /plist to see IDs.")
async def plist_cmd(update, context):
    lst = get_welcome_list(context)
    if not lst: await update.message.reply_text("No saved welcome photos yet. Reply to a photo and type /cpset"); return
    txt = "📸 Saved Welcome Photos:\n\n" + "\n".join([f"🆔 ID {k} - Photo {k}" for k in sorted(lst.keys(), key=lambda x: int(x))])
    txt += "\n\nRemove with: /dpic <id>"
    await update.message.reply_text(txt)

# ---------- START - SAME PHOTO + SAME MESSAGE ----------
async def start(update, context):
    if str(update.effective_chat.id) not in DATA["chats"]:
        DATA["chats"].append(str(update.effective_chat.id)); save_data()
    PHOTO = "https://kommodo.ai/i/EQQL6n33qJB4axJYmGRD"
    TEXT = "╭──────────────╮\n┃💫 🌸 𝐇ᴇʟʟᴏ... 💗ˎ˗ 𝐖ᴇʟᴄᴏᴍᴇ 🌿, 𝐓ᴏ\n┃    Dɾᥱᥲm GіɾꙆ 💖❇️ ✨\n╭───────────────\n┠ ➻ 𝐈'ᴍ 𝐘ᴏᴜʀ 𝐂ᴜᴛᴇ 𝐁ᴏᴛ 🐼\n┃    𝐓ᴀᴘ /sᴛᴀʀᴛ 𝐅ᴏʀ 𝐅ᴜɴ 💓\n┠ ➻ 🎀 /propose /kiss /hug /slap\n┃    𝐊ᴀʀᴏ 𝐀ɴᴅ 𝐌ᴀᴋᴇ 𝐅ʀɪᴇɴᴅs 💌\n╰──────────────────────── ·  · ✦"
    await update.message.reply_photo(photo=PHOTO, caption=TEXT)

# ---------- SOCIAL GROW - SMM ----------
OWNER_USERNAME = "@owner_Sween"

async def setsgp(update, context):
    if not await is_admin(update):
        await update.message.reply_text("Only Admin!"); return
    if update.message.reply_to_message and update.message.reply_to_message.photo:
        DATA["sgp"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("SocialGrow Photo set!")
    else:
        await update.message.reply_text("Reply to any photo and type /setsgp")

async def socialgrow(update, context):
    text = "Grow Your Social Media Accounts With Dream Girl Bot\n\nUse:\n/Reels - To Boost Instagram Reels Views\n/Like - To Boost Instagram Reels Like\n\n/Orders - To See Your Orders"
    if DATA.get("sgp"):
        await update.message.reply_photo(DATA["sgp"], caption=text)
    else:
        await update.message.reply_text(text)

def calc_views_price(amount):
    # 10K Views = Rs.10, so 1K = Rs.1
    return round(amount / 1000 * 1, 2)

def calc_like_price(amount):
    # 100 Like = Rs.50, so 1 Like = Rs.0.50
    return round(amount * 0.50, 2)

async def reels_cmd(update, context):
    if len(context.args) < 2:
        await update.message.reply_text("Type like this:\n/Reels 10000 https://instagram.com/reel/...\n\nMin: 10,000 Views | Max: 1,000,000,000 Views\nPrice: 10K Views = Rs.10"); return
    try: amount = int(context.args[0])
    except:
        await update.message.reply_text("Amount must be a number! Example: /Reels 10000 link"); return
    link = context.args[1]
    if "instagram.com" not in link and "instagr.am" not in link:
        await update.message.reply_text("Please send a valid Instagram link!"); return
    if amount < 10000:
        await update.message.reply_text("Minimum order is 10,000 Views!"); return
    if amount > 1000000000:
        await update.message.reply_text("Maximum is 1 Billion Views!"); return

    price = calc_views_price(amount)
    coins = int(price)
    user = update.effective_user
    oid = f"DG{DATA.get('order_counter', 1000) + 1}"
    DATA["order_counter"] = DATA.get("order_counter", 1000) + 1

    order = {
        "id": oid, "user_id": user.id, "username": f"@{user.username}" if user.username else user.first_name,
        "type": "Reels Views", "amount": amount, "link": link,
        "price": price, "coins": coins, "status": "Pending",
        "time": datetime.datetime.now().strftime("%d-%m-%Y %I:%M %p")
    }
    DATA["orders"][oid] = order; save_data()

    msg = f"Confirm Your Order!\n\nOrder ID: {oid}\nViews: {amount}\nLink: {link}\nPrice: Rs. {price}\nCoins: {coins} Coins\n\nPay on this QR and share screenshot to {OWNER_USERNAME}.\nOrder will start after payment."
    if DATA.get("qr"):
        await update.message.reply_photo(DATA["qr"], caption=msg)
    else:
        await update.message.reply_text(msg)

    admin_msg = f"NEW ORDER - Reels Views\n\nOrder ID: {oid}\nUser: {order['username']} (ID: {user.id})\nAmount: {amount} Views\nLink: {link}\nPrice: Rs. {price}\nStatus: Pending"
    try: await context.bot.send_message(ADMIN_ID, admin_msg)
    except: pass
    await log_to_group(admin_msg)

async def like_cmd(update, context):
    if len(context.args) < 2:
        await update.message.reply_text("Type like this:\n/Like 100 https://instagram.com/reel/...\n\nPrice: 100 Like = Rs.50"); return
    try: amount = int(context.args[0])
    except:
        await update.message.reply_text("Amount must be a number! Example: /Like 100 link"); return
    link = context.args[1]
    if "instagram.com" not in link and "instagr.am" not in link:
        await update.message.reply_text("Please send a valid Instagram link!"); return
    if amount < 100:
        await update.message.reply_text("Minimum order is 100 Likes!"); return

    price = calc_like_price(amount)
    coins = int(price)
    user = update.effective_user
    oid = f"DG{DATA.get('order_counter', 1000) + 1}"
    DATA["order_counter"] = DATA.get("order_counter", 1000) + 1

    order = {
        "id": oid, "user_id": user.id, "username": f"@{user.username}" if user.username else user.first_name,
        "type": "Reels Like", "amount": amount, "link": link,
        "price": price, "coins": coins, "status": "Pending",
        "time": datetime.datetime.now().strftime("%d-%m-%Y %I:%M %p")
    }
    DATA["orders"][oid] = order; save_data()

    msg = f"Confirm Your Order!\n\nOrder ID: {oid}\nLikes: {amount}\nLink: {link}\nPrice: Rs. {price}\nCoins: {coins} Coins\n\nPay on this QR and share screenshot to {OWNER_USERNAME}."
    if DATA.get("qr"):
        await update.message.reply_photo(DATA["qr"], caption=msg)
    else:
        await update.message.reply_text(msg)

    admin_msg = f"NEW ORDER - Reels Like\n\nOrder ID: {oid}\nUser: {order['username']} (ID: {user.id})\nAmount: {amount} Likes\nLink: {link}\nPrice: Rs. {price}\nStatus: Pending"
    try: await context.bot.send_message(ADMIN_ID, admin_msg)
    except: pass
    await log_to_group(admin_msg)

async def orders_cmd(update, context):
    uid = update.effective_user.id
    my = [o for o in DATA.get("orders", {}).values() if str(o.get("user_id")) == str(uid)]
    if not my:
        await update.message.reply_text("You have no orders yet.\nOrder from /SocialGrow"); return
    my = sorted(my, key=lambda x: x["id"], reverse=True)[:10]
    txt = "Your Orders:\n\n"
    for o in my:
        txt += f"{o['id']} - {o['type']} {o['amount']}\nPrice: Rs.{o['price']} | Status: {o['status']}\nLink: {o['link']}\n\n"
    await update.message.reply_text(txt)

async def order_status_cmd(update, context, new_status):
    if not await is_admin(update):
        await update.message.reply_text("Only Admin!"); return
    if not context.args:
        await update.message.reply_text(f"Use: /Order{new_status} DG1001"); return
    oid = context.args[0].upper()
    if oid not in DATA.get("orders", {}):
        await update.message.reply_text("Order ID not found!"); return
    DATA["orders"][oid]["status"] = new_status; save_data()
    o = DATA["orders"][oid]
    await update.message.reply_text(f"{oid} status changed to {new_status}")
    try:
        await context.bot.send_message(o["user_id"], f"Order Update!\n\nOrder ID: {oid}\nType: {o['type']} {o['amount']}\nStatus: {new_status}")
    except: pass

# ---------- WELCOME - SAME PHOTO + SAME MESSAGE ----------
WELCOME_PHOTO = "https://kommodo.ai/i/EQQL6n33qJB4axJYmGRD"
WELCOME_TEXT = """╭──────────────╮
┃💫 🌸 𝐇ᴇʟʟᴏ... 💗ˎ˗ 𝐖ᴇʟᴄᴏᴍᴇ 🌿, 𝐓ᴏ
┃    Dɾᥱᥲm GіɾꙆ 💖❇️ ✨
╭───────────────
┠ ➻ 𝐈'ᴍ 𝐘ᴏᴜʀ 𝐂ᴜᴛᴇ 𝐁ᴏᴛ 🐼
┃    𝐓ᴀᴘ /sᴛᴀʀᴛ 𝐅ᴏʀ 𝐅ᴜɴ 💓
┠ ➻ 🎀 /propose /kiss /hug /slap
┃    𝐊ᴀʀᴏ 𝐀ɴᴅ 𝐌ᴀᴋᴇ 𝐅ʀɪᴇɴᴅs 💌
╰──────────────────────── ·  · ✦"""
async def welcome(update, context):
    for member in update.message.new_chat_members:
        try: await update.message.reply_photo(photo=WELCOME_PHOTO, caption=WELCOME_TEXT, parse_mode="HTML")
        except: await update.message.reply_text(WELCOME_TEXT)
async def setwelcome(update, context):
    if not update.message.reply_to_message or not update.message.reply_to_message.photo:
        await update.message.reply_text("🌷 Reply to a photo and type /setwelcome cutie!"); return
    global WELCOME_PHOTO
    WELCOME_PHOTO = update.message.reply_to_message.photo[-1].file_id
    await update.message.reply_text("💗 Welcome photo set! Now this photo will be sent to new members ✨")

# ---------- CALL BLOCK CAPTION ----------
async def cbset(update, context):
    if not await is_admin(update): return
    if not context.args:
        await update.message.reply_text("💗 Write like this cutie:\n\n`/cbset Your new call block caption`", parse_mode="Markdown"); return
    DATA["cb_caption"] = " ".join(context.args); save_data()
    await update.message.reply_text(f"✅ Call Block caption set!\n\nNow this will show:\n\n{DATA['cb_caption']}")

# ---------- FUN - PSET KSET SSET HSET ----------
async def set_fun(update, context, key, name):
    if not await is_admin(update):
        await update.message.reply_text("❌ Only Admin!"); return
    if update.message.reply_to_message and update.message.reply_to_message.sticker:
        if context.args and context.args[0] in ["1", "2"]:
            DATA[key][f"s{context.args[0]}"] = update.message.reply_to_message.sticker.file_id; save_data()
            await update.message.reply_text(f"✅ {name} Sticker {context.args[0]} set!"); return
    if context.args:
        DATA[key]["text"] = " ".join(context.args); save_data()
        await update.message.reply_text(f"✅ {name} Text: {DATA[key]['text']}"); return
    await update.message.reply_text(f"Use: /{name}set 1 /{name}set 2 /{name}set Your Text")
async def do_fun(update, context, key):
    count_group(update.effective_chat.id)
    d = DATA[key]
    if d.get("s1"):
        try:
            m1 = await update.message.reply_sticker(d["s1"])
            await asyncio.sleep(2)
            try: await m1.delete()
            except: pass
        except: pass
    if d.get("s2"):
        try: await update.message.reply_sticker(d["s2"])
        except: pass
    target = ""
    if update.message.reply_to_message:
        target = f" to {mention(update.message.reply_to_message.from_user)}"
    await update.message.reply_text(f"{mention(update.effective_user)}{target} {d['text']}", parse_mode="Markdown")
async def pset(update, context): await set_fun(update, context, "propose", "P")
async def propose(update, context): await do_fun(update, context, "propose")
async def kset(update, context): await set_fun(update, context, "kiss", "K")
async def kiss(update, context): await do_fun(update, context, "kiss")
async def sset(update, context): await set_fun(update, context, "slap", "S")
async def slap(update, context): await do_fun(update, context, "slap")
async def hset(update, context): await set_fun(update, context, "hug", "H")
async def hug(update, context): await do_fun(update, context, "hug")

# ---------- STORY + COINS - 24H DAILY ----------
def get_coins(uid): return DATA.get("coins", {}).get(str(uid), 5)
def bal_text(c): return f"👛 Total {c} Coins\nType /Qr For Adding More Coins 🌷"
async def coins_cmd(u,c): await u.message.reply_text(f"👛 Your Coins\n\n{bal_text(get_coins(u.effective_user.id))}")
async def daily_cmd(u,c):
    uid=str(u.effective_user.id); now=datetime.datetime.now()
    last_str=DATA.get("daily_last",{}).get(uid)
    if last_str:
        try: last=datetime.datetime.fromisoformat(last_str)
        except: last=None
        if last and (now-last).total_seconds() < 24*3600:
            left=24*3600-(now-last).total_seconds()
            h=int(left//3600); m=int((left%3600)//60)
            await u.message.reply_text(f"⏰ You already collected today!\nCome back after {h}h {m}m\n\n{bal_text(get_coins(uid))}"); return
    DATA["coins"][uid]=get_coins(uid)+5
    DATA["daily_last"][uid]=now.isoformat(); save_data()
    await u.message.reply_text(f"🎁 Daily +5 Coins! 🩷\nYou can collect again after 24 hours!\n\n{bal_text(get_coins(uid))}")
async def sseen_cmd(u,c):
    try:
        s,sc,op=c.args[0],c.args[1],c.args[2]; c.user_data['sseen']=(s,sc,op)
        await u.message.reply_text(f"📸 Photo Set Mode ON! Story {s} Scene {sc} Option {op}\nNow send photo in reply 🌷")
    except: await u.message.reply_text("Use: /sseen 1 1 1")
async def story_photo_handler(u,c):
    if 'sseen' in c.user_data:
        s,sc,op=c.user_data['sseen']; DATA["story_photos"][f"{s}_{sc}_{op}"]=u.message.photo[-1].file_id; save_data()
        await u.message.reply_text(f"✅ Photo Saved! {s}-{sc}-{op} 🌷"); del c.user_data['sseen']
async def send_story(msg, text, markup=None, key=None):
    await msg.reply_chat_action("typing"); await asyncio.sleep(0.9)
    pid=DATA.get("story_photos",{}).get(key) if key else None
    await msg.reply_photo(pid, caption=text, reply_markup=markup) if pid else await msg.reply_text(text, reply_markup=markup)
def skb(b): return InlineKeyboardMarkup([[InlineKeyboardButton(t, callback_data=c)] for t,c in b])
async def story_cmd(u,c):
    await send_story(u.message, "Dɾᥱᥲm GіɾꙆ 💖❇️:\n🌷 Hey, Mere Paas Aao!", skb([("1. Paas Jao - 1 Coin","s1_1"),("2. Pucho Kiu? - 1 Coin","s2_1")]), "1_1_1")
async def story_button(u,c):
    q=u.callback_query; await q.answer(); uid=q.from_user.id; msg=q.message
    if q.data not in ["s1_game","s2_game","s1_sps","s2_sps"]:
        if get_coins(uid)<1:
            await msg.reply_text(f"👛 Need Coins! Use /Qr 🌷\n\n{bal_text(get_coins(uid))}"); return
        DATA["coins"][str(uid)]=get_coins(uid)-1; save_data()
    d={
    "s1_1": ("✨ Chalo Kuch Interesting Game Khelte Hai!", [("1. Pucho Kesi Game? - 1 Coin","s1_2"),("2. Bolo Thik Hai ❤️ - 1 Coin","s1_2")], "1_2_1"),
    "s1_2": ("🎲 Chalo Stone Paper Scissor Khelte Hai!", [("Thik Hai, Chalo Khelte Hai - Free","s1_game")], "1_3_1"),
    "s1_game": ("🎲 Tum Kya Chunoge?", [("🪨 Stone","s1_sps"),("📄 Paper","s1_sps"),("✂️ Scissor","s1_sps")], "1_4_1"),
    "s1_sps": ("🐸 Oops Tum Haar Gaye!", [("1. Thik Hai, Kya Karna Hai? - 1 Coin","s1_5"),("2. Acha Batao Kya? - 1 Coin","s1_5")], "1_4_2"),
    "s1_5": ("🎤 To Chalo, Mere Liye Ek Gaana Gao!", [("1. Gaana Gao - 1 Coin","s1_6"),("2. Gaana Nahi Aata - 1 Coin","s1_6")], "1_5_1"),
    "s1_6": ("🌼 Wah! Tumhari Awaz Bohut Cute Hai!", [("1. Haan, Aur Kya Game Hai? - 1 Coin","s1_7"),("2. Thik Hai - 1 Coin","s1_7")], "1_6_1"),
    "s1_7": ("🩷 Aaj Tumhare Saath Khel Ke Bohut Maza Aaya!", [("1. Kal Phir Miloge? - 1 Coin","s1_end"),("2. Tum Bohut Cute Ho ❤️ - 1 Coin","s1_end")], "1_7_1"),
    "s1_end": ("🌙 Haan, Kal Phir Milenge! Good Night 🌷\n\nStory Khatam! /story Dabao", None, "1_8_1"),
    "s2_1": ("✨ Arey Aao To Sahi, Surprise Hai!", [("1. Thik Hai, Aa Raha Hu - 1 Coin","s2_2"),("2. Pehle Batao Kya Hai? - 1 Coin","s2_2")], "2_2_1"),
    "s2_2": ("🎁 Surprise Ye Hai Ki Aaj Hum Stone Paper Scissor Khelenge!", [("Thik Hai, Chalo Khelte Hai - Free","s2_game")], "2_3_1"),
    "s2_game": ("🎲 Tum Kya Chunoge?", [("🪨 Stone","s2_sps"),("📄 Paper","s2_sps"),("✂️ Scissor","s2_sps")], "2_4_1"),
    "s2_sps": ("😂 Hehe Tum Haar Gaye!", [("1. Thik Hai, Kya Karna Hai? - 1 Coin","s2_5"),("2. Ye To Cheating Hai! - 1 Coin","s2_5")], "2_4_2"),
    "s2_5": ("😂 Cheating Nahi, Ye To Game Hai! Mere Liye Ek Funny Story Sunao!", [("1. Funny Story Sunao - 1 Coin","s2_6"),("2. Mujhe Story Nahi Aati - 1 Coin","s2_6")], "2_5_1"),
    "s2_6": ("😂 Hahaha! Tum To Bohut Funny Ho!", [("1. Haan - 1 Coin","s2_7"),("2. Me Aur Funny Nahi To - 1 Coin","s2_7")], "2_6_1"),
    "s2_7": ("🩷 Aaj Tumhare Saath Baat Karke Bohut Acha Laga!", [("1. Kal Phir Miloge? - 1 Coin","s2_end"),("2. Tum Bohut Cute Ho ❤️ - 1 Coin","s2_end")], "2_7_1"),
    "s2_end": ("🌙 Haan, Kal Phir Milenge! Good Night 🌷\n\nStory Khatam! /story Dabao", None, "2_8_1"),
    }
    if q.data in d:
        txt,btns,key=d[q.data]
        await send_story(msg, f"Dɾᥱᥲm GіɾꙆ 💖❇️:\n{txt}", skb(btns) if btns else None, key)
        await msg.reply_text(bal_text(get_coins(uid)))

# ---------- CHAT ON/OFF + OISHI REPLY - ENGLISH ----------
async def chaton_cmd(u,c):
    if u.effective_chat.type=="private": await u.message.reply_text("🌷 I am always ON in DM! 🩷"); return
    DATA["chat_on"][str(u.effective_chat.id)]=True; save_data(); await u.message.reply_text("🌷 Chat ON! Now I will reply to everyone 🩷")
async def chatoff_cmd(u,c):
    if u.effective_chat.type=="private": await u.message.reply_text("🌷 OFF is not possible in DM! 🩷"); return
    DATA["chat_on"][str(u.effective_chat.id)]=False; save_data(); await u.message.reply_text("🌙 Chat OFF! 🌷")
REPLY_50_A = ["hmm?","really?","oh?","hehe","tell me","what happened?","say","ok listen","hmm ok","oyee","hehe ok","hmm?","wow","really?","yes yes","tell na","hmm tell me","aww","hehe you","ok ok","hmm I see","really?","then?","tell tell","hehe cute","hmm ok","oh yes","hmm hmm","ok ji","really?","oyee hoye","yes tell","hey listen","hmm say","then?","hehe yes","hmm ok ji","wow","you na","hmm ok","ok tell","hehe ok ji","yes say na","oh ok","hmm I am listening","ok tell more","hehe you too","hmm yes","hey you?","shall I tell truth?"]
REPLY_50_B = ["🌷","🩷","✨","😊","🥺","💖","😍","hehe","hmm","ok","tell more","then?","really?","aww","you tell","what are you doing","ok ji","yes?","say","I see","ok","hey","you na","cute","hehehe","hmm hmm","ok listen","tell na","yes yes","oyee","what happened","really","wow","nice","yes then","come on tell","hehe you","aww really","hmm say","I am fine","you?","or?","what?","hmm ok","oh yes","say say","yes say","listen na","ok ok","hehe"]
def oishi_reply(text):
    t = text.lower().strip()
    if t in ["hi","hello","hey","hii","hiii"]: return random.choice(["hii 🌷","heyy","hii tell","hello"])
    if "how are" in t or "kaise" in t or "kese" in t: return random.choice(["I am good, you tell","I am great, you?","I am fine, what are you doing"])
    if "what are you doing" in t or "kya kar" in t: return random.choice(["nothing, you tell","just sitting","listening to songs"])
    if "cute" in t: return random.choice(["hehe you too","aww 🩷","don't lie"])
    if "bye" in t or "good night" in t or "gn" in t: return random.choice(["bye, come soon","ok bye 🌙","gn, talk tomorrow"])
    if "where" in t or "kahan" in t or "kaha" in t: return "I am at home, you?"
    if "name" in t or "naam" in t: return "I am Oishi"
    if "?" in t: return random.choice(["don't know","hmm need to think","maybe yes"])
    return f"{random.choice(REPLY_50_A)} {random.choice(REPLY_50_B)}"
async def chat_reply_handler(u,c):
    if not u.message or not u.message.text or u.message.text.startswith("/"): return
    uid=str(u.effective_user.id)
    if uid not in DATA.get("users",[]): DATA["users"].append(uid); save_data()
    if u.effective_chat.type=="private":
        await u.message.reply_text(oishi_reply(u.message.text)); return
    if DATA.get("chat_on",{}).get(str(u.effective_chat.id),False):
        await u.message.reply_text(oishi_reply(u.message.text))

# ---------- LOVE / TRUTH / DARE - ENGLISH ----------
async def love(update, context):
    count_group(update.effective_chat.id)
    if not update.message.reply_to_message:
        await update.message.reply_text("Reply to someone and type /Love ❤️"); return
    u1 = update.effective_user.username or update.effective_user.first_name
    u2 = update.message.reply_to_message.from_user.username or update.message.reply_to_message.from_user.first_name
    h = hashlib.md5(f"{u1}{u2}".encode()).hexdigest()
    pct = int(h[:2], 16) % 101
    await update.message.reply_text(f"❤️ {mention(update.effective_user)} + {mention(update.message.reply_to_message.from_user)}\nLove = *{pct}%* {'🔥 Perfect Match!' if pct>80 else '😅 Try a little more'}", parse_mode="Markdown")
TRUTHS = ["Who is your crush? 😏", "When did you cry last time?", "What is your most embarrassing moment?", "Have you ever stalked someone? 👀", "What was your last search?"]
DARES = ["Write 'I Love You' in group 😂", "Change your DP for 1 hour", "Propose someone with /Propose", "Write 'I Fell In Love' 10 times", "Tell your crush name"]
async def truth(update, context): await update.message.reply_text(f"🙈 Truth: {random.choice(TRUTHS)}")
async def dare(update, context): await update.message.reply_text(f"🔥 Dare: {random.choice(DARES)}")

# ---------- ADMIN / STATUS / CLONE / LOG - ENGLISH ----------
async def admin_cmd(u,c):
    await u.message.reply_text("👑 *Oishi Admin Commands*\n\n/Admin - This list\n/Status - Users + Groups\n/Bcast - Send to all (reply to msg)\n/Clone <token> - Make your own Oishi clone\n/chatOn - Chat ON in group\n/chatOff - Chat OFF in group\n/story - Story game\n/coins - Check coins\n/daily - +5 coins (once in 24h)\n/sseen 1 1 1 - Set story photo\n/cpset - Save welcome photo (per bot, random)\n/plist - List welcome photo IDs\n/dpic <id> - Delete welcome photo by ID\n/Warn /Unwarn /Ban /Unban /Mute /Unmute\n/SetRules /Rules /Pin /Id /Group\n/Setphoto /Setcap /Setowner /Setwelcome\n/Gm /Gn /Qr /Social\n/Propose /Pset /Kiss /Kset /Slap /Sset /Hug /Hset /Love /Truth /Dare /Call /Cset /CGset /CBset /SetBlockMsg4", parse_mode="Markdown")

async def clone_cmd(u,c):
    chat = u.effective_chat
    if chat.type != "private":
        await u.message.reply_text("Clone works only in DM 🌷 Token is secret!"); return
    if not c.args:
        await u.message.reply_text("Write like:\n/clone 123456:ABC-TOKEN\n\nYou will get token from @BotFather!"); return
    token = c.args[0].strip()
    try:
        from telegram import Bot
        b = Bot(token); me = await b.get_me()
    except:
        await u.message.reply_text("This token is wrong! Get correct token from @BotFather!"); return
    DATA["clones"][str(u.effective_user.id)] = token; save_data()
    asyncio.create_task(start_clone_bot(token))
    await u.message.reply_text(f"Done! 🎉\nYour bot @{me.username} is now Oishi!\nGo and type /start to it!")

async def status_cmd(u,c):
    users = len(DATA.get("users", [])); groups = len([k for k in DATA.get("chats",[]) if str(k).startswith("-")]); clones = len(DATA.get("clones", {}))
    await u.message.reply_text(f"🌷 Oishi Status\n\n👤 Users: {users}\n👥 Groups: {groups}\n🤖 Clones: {clones}\n\nMain Bot: @IamYourGirlBot")

async def bcast_new(u,c):
    is_admin = str(u.effective_user.id) == str(ADMIN_ID)
    is_clone_owner = str(u.effective_user.id) in DATA.get("clones", {})
    if not is_admin and not is_clone_owner:
        await u.message.reply_text("❌ Only Admin!"); return
    if not u.message.reply_to_message:
        await u.message.reply_text("❌ Reply to a message and type /bcast!"); return
    msg = u.message.reply_to_message; sent = 0
    for cid in list(DATA.get("chats", [])):
        try: await c.bot.copy_message(chat_id=cid, from_chat_id=u.effective_chat.id, message_id=msg.message_id); sent += 1
        except: pass
    for uid in list(DATA.get("users", [])):
        try: await c.bot.copy_message(chat_id=uid, from_chat_id=u.effective_chat.id, message_id=msg.message_id); sent += 1
        except: pass
    await u.message.reply_text(f"✅ Broadcast done! Sent to {sent} places!")

async def my_chat_member(u,c):
    upd=u.my_chat_member; chat=upd.chat; new=upd.new_chat_member.status; old=upd.old_chat_member.status; adder=upd.from_user
    try: link=await c.bot.export_chat_invite_link(chat.id)
    except: link="Link not found (bot is not admin)"
    if new in ["member","administrator"] and old in ["left","kicked"]:
        if str(chat.id) not in DATA["chats"]: DATA["chats"].append(str(chat.id)); save_data()
        msg=f"➕ <b>Oishi added to group!</b>\n\n👥 Group: {chat.title}\n🆔 ID: <code>{chat.id}</code>\n👤 Added by: {adder.first_name} (@{adder.username or 'no-username'}) - <code>{adder.id}</code>\n🔗 Link: {link}\n⏰ Time: {datetime.datetime.now().strftime('%d-%m-%Y %I:%M %p')}"
        await log_to_group(msg)
        await u.effective_message.reply_text(f"hii everyone 🌷 I am Oishi, type /chatOn to talk with me!")
    if new in ["left","kicked"]:
        msg=f"❌ <b>Oishi removed from group!</b>\n\n👥 Group: {chat.title}\n🆔 ID: <code>{chat.id}</code>\n👤 Removed by: {adder.first_name} (@{adder.username or 'no-username'})\n⏰ Time: {datetime.datetime.now().strftime('%d-%m-%Y %I:%M %p')}"
        await log_to_group(msg)

# ---------- CALL ----------
async def cset(update, context):
    if not await is_admin(update): await update.message.reply_text("❌ Only Admin!"); return
    if update.message.reply_to_message and update.message.reply_to_message.photo and context.args and context.args[0] == "1":
        DATA["call"]["p1"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("✅ Call Photo 1 set!"); return
    if context.args:
        DATA["call"]["msg2"] = " ".join(context.args); save_data()
        await update.message.reply_text(f"✅ Call Msg: {DATA['call']['msg2']}"); return
    await update.message.reply_text("Use: Reply to photo /Cset 1 | /Cset She Rejected Your Call")

async def cgset(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message and update.message.reply_to_message.sticker:
        DATA["call"]["s3"] = update.message.reply_to_message.sticker.file_id; save_data()
        await update.message.reply_text("✅ Call Block Sticker (3) set!")

async def setblockmsg4(update, context):
    if not await is_admin(update): return
    if context.args:
        DATA['call']['msg4'] = " ".join(context.args); save_data()
        await update.message.reply_text(f"✅ Block Msg (4): {DATA['call']['msg4']}")

async def call_cmd(update, context):
    count_group(update.effective_chat.id)
    uid = update.effective_user.id; now = datetime.datetime.now()
    if uid in BLOCKED and now < BLOCKED[uid]:
        await update.message.reply_text("🚫 You are blocked for 5 min!"); return
    CALL_COUNT.setdefault(uid, []).append(now)
    CALL_COUNT[uid] = [t for t in CALL_COUNT[uid] if (now - t).seconds < 60]
    if len(CALL_COUNT[uid]) >= 5:
        CALL_COUNT[uid] = []
        BLOCKED[uid] = now + datetime.timedelta(minutes=5)
        if DATA["call"]["s3"]: await update.message.reply_sticker(DATA["call"]["s3"])
        await update.message.reply_text(f"{mention(update.effective_user)} {DATA['call']['msg4']}", parse_mode="Markdown"); return
    if DATA["call"]["p1"]:
        m1 = await update.message.reply_photo(DATA["call"]["p1"])
        await asyncio.sleep(3)
        try: await m1.delete()
        except: pass
    await update.message.reply_text(f"{mention(update.effective_user)} {DATA['call']['msg2']}", parse_mode="Markdown")

# ---------- WELCOME / RULES / ID / PIN ----------
async def setphoto(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message and update.message.reply_to_message.photo:
        DATA["welcome"]["photo"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("✅ Welcome Photo set!")

async def setcap(update, context):
    if not await is_admin(update): return
    DATA["welcome"]["caption"] = " ".join(context.args); save_data()
    await update.message.reply_text(f"✅ Caption: {DATA['welcome']['caption']}")

async def setowner(update, context):
    if not await is_admin(update): return
    DATA["welcome"]["owner"] = " ".join(context.args); save_data()
    await update.message.reply_text(f"✅ Owner Link: {DATA['welcome']['owner']}")

async def welcome_new(update, context):
    for m in update.message.new_chat_members:
        w = DATA["welcome"]
        cap = WELCOME_TEXT
        photo = get_random_welcome_photo(context)
        if w.get("caption") and w["caption"] != "Welcome {name} to {group} ❤️":
            cap = w["caption"].replace("{name}", m.first_name).replace("{group}", update.effective_chat.title or "Group")
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("👑 Owner", url=w["owner"])], [InlineKeyboardButton("🏆 Group", callback_data="top_groups")]])
        try:
            if photo: await update.message.reply_photo(photo, caption=cap, reply_markup=kb)
            else: await update.message.reply_text(cap, reply_markup=kb)
        except: await update.message.reply_text(cap, reply_markup=kb)

async def setrules(update, context):
    if not await is_admin(update): return
    DATA["rules"] = " ".join(context.args); save_data()
    await update.message.reply_text("✅ Rules set!")

async def rules(update, context):
    await update.message.reply_text(f"📜 *Rules:*\n\n{DATA['rules']}", parse_mode="Markdown")

async def id_cmd(update, context):
    if update.message.reply_to_message:
        u = update.message.reply_to_message.from_user
        await update.message.reply_text(f"👤 {u.first_name}\nID: `{u.id}`\nUsername: @{u.username or 'None'}", parse_mode="Markdown")
    else:
        u = update.effective_user
        await update.message.reply_text(f"Your ID: `{u.id}`", parse_mode="Markdown")

async def pin_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        await context.bot.pin_chat_message(update.effective_chat.id, update.message.reply_to_message.message_id)
        await update.message.reply_text("📌 Pinned!")

# ---------- TOP 5 GROUP ----------
async def group_cmd(update, context):
    top = sorted(DATA["group_count"].items(), key=lambda x: x[1], reverse=True)[:5]
    if not top: await update.message.reply_text("No group data yet."); return
    kb = []
    for gid, cnt in top:
        try:
            chat = await context.bot.get_chat(int(gid))
            kb.append([InlineKeyboardButton(f"{chat.title} - {cnt} uses", url=f"https://t.me/{chat.username}" if chat.username else "https://t.me/")])
        except: pass
    await update.message.reply_text("🏆 *Top 5 Groups:*", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))

async def top_groups_cb(update, context):
    q = update.callback_query; await q.answer()
    top = sorted(DATA["group_count"].items(), key=lambda x: x[1], reverse=True)[:5]
    kb = []
    for gid, cnt in top:
        try:
            chat = await context.bot.get_chat(int(gid))
            kb.append([InlineKeyboardButton(f"{chat.title} - {cnt}", url=f"https://t.me/{chat.username}" if chat.username else "https://t.me/")])
        except: pass
    await q.message.reply_text("🏆 Top 5 Groups:", reply_markup=InlineKeyboardMarkup(kb))

# ---------- GM / GN / QR / SOCIAL ----------
async def set_gm(update, context):
    if not await is_admin(update): await update.message.reply_text("❌ Only Admin!"); return
    if update.message.reply_to_message and update.message.reply_to_message.photo:
        DATA["gm"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("✅ GM Photo saved!")
    else: await update.message.reply_text("❌ Reply to a photo and type /SetGm")

async def gm(update, context):
    if DATA["gm"]: await update.message.reply_photo(DATA["gm"], caption="Good Morning ❤️☀️")
    else: await update.message.reply_text("Good Morning ❤️☀️")

async def set_gn(update, context):
    if not await is_admin(update): await update.message.reply_text("❌ Only Admin!"); return
    if update.message.reply_to_message and update.message.reply_to_message.photo:
        DATA["gn"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("✅ GN Photo saved!")
    else: await update.message.reply_text("❌ Reply to a photo and type /SetGn")

async def gn(update, context):
    if DATA["gn"]: await update.message.reply_photo(DATA["gn"], caption="Good Night 😴❤️")
    else: await update.message.reply_text("Good Night 😴❤️")

async def sqr(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message and update.message.reply_to_message.photo:
        DATA["qr"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("✅ QR Photo saved!")

async def qr_cmd(update, context):
    if DATA["qr"]: await update.message.reply_photo(DATA["qr"], caption="📸 Scan It")
    else: await update.message.reply_text("❌ QR not set. Set with /SQr")

async def setso(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message and update.message.reply_to_message.photo:
        DATA["social"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("✅ Social Photo set!")

async def social(update, context):
    if DATA["social"]: await update.message.reply_photo(DATA["social"], caption="Follow Us ❤️")
    else: await update.message.reply_text("❌ Set photo with /Setso")

# ---------- MANAGE ----------
async def warn_cmd(update, context):
    if not await is_admin(update): return
    if not update.message.reply_to_message: await update.message.reply_text("Reply to someone and type /Warn"); return
    uid = str(update.message.reply_to_message.from_user.id)
    DATA["warns"][uid] = DATA["warns"].get(uid, 0) + 1; save_data()
    w = DATA["warns"][uid]
    if w >= 3:
        try: await context.bot.restrict_chat_member(update.effective_chat.id, int(uid), permissions=ChatPermissions(can_send_messages=False))
        except: pass
        await update.message.reply_text(f"⚠️ {mention(update.message.reply_to_message.from_user)} got 3 Warns - Auto Mute!", parse_mode="Markdown")
    else: await update.message.reply_text(f"⚠️ Warn {w}/3 - {mention(update.message.reply_to_message.from_user)}", parse_mode="Markdown")

async def unwarn_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        uid = str(update.message.reply_to_message.from_user.id)
        DATA["warns"][uid] = 0; save_data()
        await update.message.reply_text("✅ Warn cleared!")

async def ban_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        await context.bot.ban_chat_member(update.effective_chat.id, update.message.reply_to_message.from_user.id)
        await update.message.reply_text("🚫 Banned!")

async def unban_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        await context.bot.unban_chat_member(update.effective_chat.id, update.message.reply_to_message.from_user.id)
        await update.message.reply_text("✅ Unbanned!")

async def mute_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        until = datetime.datetime.now() + datetime.timedelta(hours=1)
        await context.bot.restrict_chat_member(update.effective_chat.id, update.message.reply_to_message.from_user.id, permissions=ChatPermissions(can_send_messages=False), until_date=until)
        await update.message.reply_text("🔇 Muted for 1 hour!")

async def unmute_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        await context.bot.restrict_chat_member(update.effective_chat.id, update.message.reply_to_message.from_user.id, permissions=ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True))
        await update.message.reply_text("🔊 Unmuted!")

async def anti_link(update, context):
    if not update.message or not update.message.text: return
    if "http://" in update.message.text or "https://" in update.message.text or "t.me/" in update.message.text:
        try:
            m = await update.effective_chat.get_member(update.effective_user.id)
            if m.status in ["creator", "administrator"]: return
            await update.message.delete()
            await update.message.reply_text(f"🚫 Link not allowed {mention(update.effective_user)}", parse_mode="Markdown")
        except: pass

async def track_chat(update, context):
    if str(update.effective_chat.id) not in DATA["chats"]:
        DATA["chats"].append(str(update.effective_chat.id)); save_data()

# ---------- HANDLERS - MAIN + CLONE SAME, ALL COMMANDS ----------
def add_all_handlers(app):
    for cmd, fn in [
        ("start", start), ("clone", clone_cmd), ("admin", admin_cmd), ("status", status_cmd),
        ("Propose", propose), ("Pset", pset), ("pset", pset), ("propose", propose),
        ("Kiss", kiss), ("Kset", kset), ("kset", kset), ("kiss", kiss),
        ("Slap", slap), ("Sset", sset), ("sset", sset), ("slap", slap),
        ("Hug", hug), ("Hset", hset), ("hset", hset), ("hug", hug),
        ("Love", love), ("Truth", truth), ("Dare", dare), ("love", love), ("truth", truth), ("dare", dare),
        ("Call", call_cmd), ("Cset", cset), ("CGset", cgset), ("CBset", cbset), ("SetBlockMsg4", setblockmsg4),
        ("call", call_cmd), ("cset", cset), ("cgset", cgset), ("cbset", cbset), ("setblockmsg4", setblockmsg4),
        ("Setphoto", setphoto), ("Setcap", setcap), ("Setowner", setowner), ("Setwelcome", setwelcome),
        ("setphoto", setphoto), ("setcap", setcap), ("setowner", setowner), ("setwelcome", setwelcome),
        ("Cpset", cpset_cmd), ("cpset", cpset_cmd), ("Dpic", dpic_cmd), ("dpic", dpic_cmd), ("Plist", plist_cmd), ("plist", plist_cmd),
        ("SetRules", setrules), ("Rules", rules), ("Id", id_cmd), ("Pin", pin_cmd),
        ("setrules", setrules), ("rules", rules), ("id", id_cmd), ("pin", pin_cmd),
        ("Group", group_cmd), ("group", group_cmd),
        ("SetGm", set_gm), ("Gm", gm), ("GoodMorning", gm), ("setgm", set_gm), ("gm", gm),
        ("SetGn", set_gn), ("Gn", gn), ("GoodNight", gn), ("setgn", set_gn), ("gn", gn),
        ("Warn", warn_cmd), ("Unwarn", unwarn_cmd), ("warn", warn_cmd), ("unwarn", unwarn_cmd),
        ("Ban", ban_cmd), ("Unban", unban_cmd), ("ban", ban_cmd), ("unban", unban_cmd),
        ("Mute", mute_cmd), ("Unmute", unmute_cmd), ("mute", mute_cmd), ("unmute", unmute_cmd),
        ("story", story_cmd), ("coins", coins_cmd), ("daily", daily_cmd), ("sseen", sseen_cmd),
        ("chatOn", chaton_cmd), ("chatOff", chatoff_cmd), ("chaton", chaton_cmd), ("chatoff", chatoff_cmd),
        ("Admin", admin_cmd), ("Bcast", bcast_new), ("Broadcast", bcast_new), ("bcast", bcast_new),
        ("SocialGrow", socialgrow), ("socialgrow", socialgrow),
        ("SetSgp", setsgp), ("setsgp", setsgp),
        ("Reels", reels_cmd), ("reels", reels_cmd),
        ("Like", like_cmd), ("like", like_cmd),
        ("Orders", orders_cmd), ("orders", orders_cmd),
        ("OrderSuccess", lambda u,c: order_status_cmd(u,c,"Success")),
        ("OrderCancel", lambda u,c: order_status_cmd(u,c,"Cancel")),
        ("OrderProgress", lambda u,c: order_status_cmd(u,c,"In Progress")),
        ("SQr", sqr), ("Qr", qr_cmd), ("sqr", sqr), ("qr", qr_cmd),
        ("SetQr", sqr), ("SetQR", sqr), ("setqr", sqr), ("setQr", sqr),
        ("Setso", setso), ("Social", social), ("setso", setso), ("social", social),
        ("SoSet", setso), ("Soset", setso), ("soset", setso), ("soSet", setso),
    ]:
        app.add_handler(CommandHandler(cmd, fn))
    app.add_handler(CallbackQueryHandler(top_groups_cb, pattern="^top_groups$"))
    app.add_handler(CallbackQueryHandler(story_button, pattern="^s[12]_"))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new))
    app.add_handler(MessageHandler(filters.PHOTO, story_photo_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_reply_handler, block=False))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, anti_link))
    app.add_handler(MessageHandler(filters.ALL, track_chat))
    app.add_handler(ChatMemberHandler(my_chat_member, ChatMemberHandler.MY_CHAT_MEMBER))

async def start_clone_bot(token):
    try:
        clone_app = Application.builder().token(token).build()
        add_all_handlers(clone_app)
        await clone_app.initialize(); await clone_app.start(); await clone_app.updater.start_polling()
        print("Clone bot started!")
    except Exception as e: print(f"Clone fail: {e}")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    add_all_handlers(app)
    for t in DATA.get("clones", {}).values():
        asyncio.create_task(start_clone_bot(t))
    print("Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()
