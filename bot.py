import json, os, asyncio, datetime, random, hashlib
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ChatPermissions
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes, ChatMemberHandler

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))  # Ye naya hai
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
    "rules": "Abhi Rules set nahi huye. Admin /SetRules se set kare.",
    "gm": None, "gn": None, "qr": None, "social": None,
    "warns": {}, "chats": [], "group_count": {},
    "coins": {}, "chat_on": {}, "story_photos": {},
    "clones": {}, "users": [], "clone_chats": {},
})
def save_data(): save("data.json", DATA)
for k,v in {"clones":{},"users":[],"clone_chats":{},"coins":{},"chat_on":{},"story_photos":{}}.items():
    DATA.setdefault(k,v)
CALL_COUNT = {}
BLOCKED = {}

async def is_admin(update):
    if update.effective_user.id == ADMIN_ID:
        return True
    if update.effective_chat.type == "private":
        return False
    try:
        m = await update.effective_chat.get_member(update.effective_user.id)
        return m.status in ["creator", "administrator"]
    except:
        return False
def mention(user):
    return f"@{user.username}" if user.username else f"[{user.first_name}](tg://user?id={user.id})"

def count_group(chat_id):
    DATA["group_count"][str(chat_id)] = DATA["group_count"].get(str(chat_id), 0) + 1
    save_data()

# ---------- START ----------
async def start(update, context):
    if update.effective_chat.id not in DATA["chats"]:
        DATA["chats"].append(str(update.effective_chat.id)); save_data()
    
    PHOTO = "https://kommodo.ai/i/EQQL6n33qJB4axJYmGRD"
    TEXT = "╭──────────────╮\n┃💫 🌸 𝐇ᴇʟʟᴏ... 💗ˎ˗ 𝐖ᴇʟᴄᴏᴍᴇ 🌿, 𝐓ᴏ\n┃    Dɾᥱᥲm GіɾꙆ 💖❇️ ✨\n╭───────────────\n┠ ➻ 𝐈'ᴍ 𝐘ᴏᴜʀ 𝐂ᴜᴛᴇ 𝐁ᴏᴛ 🐼\n┃    𝐓ᴀᴘ /sᴛᴀʀᴛ 𝐅ᴏʀ 𝐅ᴜɴ 💓\n┠ ➻ 🎀 /propose /kiss /hug /slap\n┃    𝐊ᴀʀᴏ 𝐀ɴᴅ 𝐌ᴀᴋᴇ 𝐅ʀɪᴇɴᴅs 💌\n╰──────────────────────── ·  · ✦"

    await update.message.reply_photo(photo=PHOTO, caption=TEXT)

# ===== WELCOME SYSTEM =====

WELCOME_PHOTO = "https://kommodo.ai/i/EQQL6n33qJB4axJYmGRD"  # Yahan apni photo ka link daal do
WELCOME_TEXT = """╭──────────────╮
┃💫 🌸 𝐇ᴇʟʟᴏ... 💗ˎ˗ 𝐖ᴇʟᴄᴏᴍᴇ 🌿, 𝐓ᴏ
┃    Dɾᥱᥲm GіɾꙆ 💖❇️ ✨
╭───────────────
┠ ➻ 𝐈'ᴍ 𝐘ᴏᴜʀ 𝐂ᴜᴛᴇ 𝐁ᴏᴛ 🐼
┃    𝐓ᴀᴘ /sᴛᴀʀᴛ 𝐅ᴏʀ 𝐅ᴜɴ 💓
┠ ➻ 🎀 /propose /kiss /hug /slap
┃    𝐊ᴀʀᴏ 𝐀ɴᴅ 𝐌ᴀᴋᴇ 𝐅ʀɪᴇɴᴅs 💌
╰──────────────────────── ·  · ✦"""

# Naya member aane pe photo + text aayega
async def welcome(update, context):
    for member in update.message.new_chat_members:
        try:
            await update.message.reply_photo(
                photo=WELCOME_PHOTO,
                caption=WELCOME_TEXT,
                parse_mode="HTML"
            )
        except:
            # Agar photo me problem ho toh sirf text bhej dega
            await update.message.reply_text(WELCOME_TEXT)

# /setwelcome - Photo change karne ke liye
# Kisi photo pe reply karke /setwelcome likho
async def setwelcome(update, context):
    if not update.message.reply_to_message or not update.message.reply_to_message.photo:
        await update.message.reply_text("🌷 Kisi photo pe reply karke /setwelcome likho cutie!")
        return
    
    global WELCOME_PHOTO
    WELCOME_PHOTO = update.message.reply_to_message.photo[-1].file_id
    await update.message.reply_text("💗 Welcome photo set ho gaya! Ab naya member aane pe yehi photo aayegi ✨")

# Handlers - apne main me add karna
# app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome))
# app.add_handler(CommandHandler("setwelcome", setwelcome))

# ===== CALL BLOCK CAPTION SYSTEM =====

# /cbset <naya caption> - Call Block ka caption set karne ke liye
async def cbset(update, context):
    if not context.args:
        await update.message.reply_text(
            "💗 Aise likho cutie:\n\n"
            "`/cbset Ye mera naya call block caption hai`",
            parse_mode="Markdown"
        )
        return
    
    new_caption = " ".join(context.args)
    DATA["cb_caption"] = new_caption
    save_data()
    
    await update.message.reply_text(
        f"✅ Call Block caption set ho gaya!\n\n"
        f"Ab ye aayega:\n\n{new_caption}"
    )

# Call Block me caption dikhane ke liye ye use karo
# caption = DATA.get("cb_caption", "Default Call Block Caption Yahan")

# ---------- FUN SYSTEM - Propose / Kiss / Slap / Hug ----------
async def set_fun(update, context, key, name):
    if not await is_admin(update):
        await update.message.reply_text("❌ Sirf Admin!"); return
    if update.message.reply_to_message and update.message.reply_to_message.sticker:
        if context.args and context.args[0] in ["1", "2"]:
            DATA[key][f"s{context.args[0]}"] = update.message.reply_to_message.sticker.file_id; save_data()
            await update.message.reply_text(f"✅ {name} Sticker {context.args[0]} set!"); return
    if context.args:
        DATA[key]["text"] = " ".join(context.args); save_data()
        await update.message.reply_text(f"✅ {name} Text: {DATA[key]['text']}"); return
    await update.message.reply_text(f"Use: /{name}set 1 /{name}set 2 /{name}set Tumhara Text")

async def do_fun(update, context, key):
    count_group(update.effective_chat.id)
    d = DATA[key]
    if not d["s1"] or not d["s2"]:
        await update.message.reply_text("❌ Admin ne set nahi kiya"); return
    m1 = await update.message.reply_sticker(d["s1"])
    await asyncio.sleep(3)
    try: await m1.delete()
    except: pass
    await update.message.reply_sticker(d["s2"])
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

# ---------- STORY + CHAT FEATURES ----------

def get_coins(uid):
    return DATA.get("coins", {}).get(str(uid), 5)
def bal_text(c):
    return f"👛 Total {c} Coins\nType /Qr For Adding More Coins 🌷"

async def coins_cmd(u,c): await u.message.reply_text(f"👛 Your Coins\n\n{bal_text(get_coins(u.effective_user.id))}")
async def daily_cmd(u,c):
    uid=str(u.effective_user.id); DATA["coins"][uid]=get_coins(uid)+5; save_data()
    await u.message.reply_text(f"🎁 Daily +5 Coins! 🩷\n\n{bal_text(get_coins(uid))}")
async def sseen_cmd(u,c):
    try:
        s,sc,op=c.args[0],c.args[1],c.args[2]; c.user_data['sseen']=(s,sc,op)
        await u.message.reply_text(f"📸 Photo Set Mode ON! Story {s} Scene {sc} Option {op}\nAb reply me photo bhejo 🌷")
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

async def chaton_cmd(u,c):
    if u.effective_chat.type=="private": await u.message.reply_text("🌷 DM Me To Mai Hamesha ON Hu! 🩷"); return
    DATA["chat_on"][str(u.effective_chat.id)]=True; save_data(); await u.message.reply_text("🌷 Chat ON Ho Gaya! Ab Mai Sabka Reply Karungi 🩷")
async def chatoff_cmd(u,c):
    if u.effective_chat.type=="private": await u.message.reply_text("🌷 DM Me OFF Nahi Hota! 🩷"); return
    DATA["chat_on"][str(u.effective_chat.id)]=False; save_data(); await u.message.reply_text("🌙 Chat OFF Ho Gaya! 🌷")
# ---------- OISHI - Real Girl Style Short Reply ----------
REPLY_50_A = [
"hmm?", "acha?", "sach me?", "hehe", "hmm btao", "arey?", "kya hua?",
"han bolo", "acha suno", "hmm acha", "oyee", "hehe acha", "hmm?",
"are wah", "sachi?", "han han", "bolo na", "hmm btao na", "aww",
"hehe tum na", "acha acha", "hmm samajh gayi", "arey sach me?",
"han to?", "btao btao", "hehe cute", "hmm thik hai", "arey haa",
"hmm hmm", "acha ji", "sachi me?", "oyee hoye", "han batao",
"arey suno", "hmm bolo", "acha fir?", "hehe han", "hmm acha ji",
"arey wah", "tum na", "hmm thik", "acha btao", "hehe acha ji",
"han bolo na", "arey acha", "hmm sun rhi hu", "acha or btao",
"hehe tum bhi na", "hmm han", "arey tum?", "sach bolu?"
]

REPLY_50_B = [
"🌷", "🩷", "✨", "😊", "🥺", "💖", "😍", "hehe", "hmm", "acha",
"or btao", "fir?", "sachi?", "aww", "tum btao", "kya kar rhe ho",
"acha ji", "han?", "bolo", "samajh gayi", "thik hai", "arey",
"tum na", "cute", "hehehe", "hmm hmm", "acha suno", "btao na",
"han han", "oyee", "kya hua", "sach me", "arey wah", "mast",
"han to", "chalo btao", "hehe tum", "aww sach me", "hmm bolo",
"thik hu", "tum?", "or?", "kya?", "hmm acha", "arey haa",
"bolo bolo", "han bolo", "suno na", "acha acha", "hehe"
]
def oishi_reply(text):
    t = text.lower().strip()
    if t in ["hi","hello","hey","hii","hiii"]: return random.choice(["hii 🌷","heyy","hii btao","hello"])
    if "kaise" in t or "kese" in t or "kaisi" in t: return random.choice(["thik hu tum btao","mast hu tum?","thik hu, tum kya kar rhe ho"])
    if "kya kar" in t: return random.choice(["kuch ni, tum btao","bas aise hi baithe hu","song sun rhi hu"])
    if "cute" in t: return random.choice(["hehe tum bhi","aww 🩷","jhooth mat bolo"])
    if "bye" in t or "good night" in t or "gn" in t: return random.choice(["bye, jaldi aana","ok bye 🌙","gn, kal baat karte hai"])
    if "kahan" in t or "kaha" in t: return "ghar pe hu, tum?"
    if "naam" in t: return "oishi hu"
    if "?" in t: return random.choice(["pata ni","hmm sochna padega","shayad haa"])
    return f"{random.choice(REPLY_50_A)} {random.choice(REPLY_50_B)}"

async def chat_reply_handler(u,c):
    if not u.message or not u.message.text or u.message.text.startswith("/"): return
    # user track karo - /status ke liye
    uid=str(u.effective_user.id)
    if uid not in DATA.get("users",[]): DATA["users"].append(uid); save_data()
    if u.effective_chat.type=="private":
        await u.message.reply_text(oishi_reply(u.message.text)); return
    if DATA.get("chat_on",{}).get(str(u.effective_chat.id),False):
        await u.message.reply_text(oishi_reply(u.message.text))
    
# ---------- LOVE / TRUTH / DARE ----------
async def love(update, context):
    count_group(update.effective_chat.id)
    if not update.message.reply_to_message:
        await update.message.reply_text("Kisi pe reply karke /Love likho ❤️"); return
    u1 = update.effective_user.username or update.effective_user.first_name
    u2 = update.message.reply_to_message.from_user.username or update.message.reply_to_message.from_user.first_name
    h = hashlib.md5(f"{u1}{u2}".encode()).hexdigest()
    pct = int(h[:2], 16) % 101
    await update.message.reply_text(f"❤️ {mention(update.effective_user)} + {mention(update.message.reply_to_message.from_user)}\nLove = *{pct}%* {'🔥 Perfect Match!' if pct>80 else '😅 Thoda Try Karo'}", parse_mode="Markdown")

TRUTHS = ["Tumhara crush kaun hai? 😏", "Last baar kab roye the?", "Sabse embarrassing moment kya tha?", "Kisi ko stalk kiya hai? 👀", "Phone ka last search kya tha?"]
DARES = ["Group me 'I Love You' likho 😂", "Apni DP 1 ghante ke liye change karo", "Kisi ko propose karo /Propose se", "10 baar 'Mujhe Pyaar Ho Gaya' likho", "Apna crush ka naam batao"]
async def truth(update, context): await update.message.reply_text(f"🙈 Truth: {random.choice(TRUTHS)}")
async def dare(update, context): await update.message.reply_text(f"🔥 Dare: {random.choice(DARES)}")

# ---------- ADMIN / STATUS / CLONE / LOG ----------
async def admin_cmd(u,c):
    await u.message.reply_text(
    "👑 *Oishi Admin Commands*\n\n"
    "/Admin - Ye list\n/Status - Users + Groups\n/Bcast - Sabko msg (reply karke)\n/Clone <token> - Apna Oishi clone banao\n/chatOn - Group me chat ON\n/chatOff - Group me chat OFF\n/story - Story game\n/coins - Coins dekho\n/daily - +5 coins\n/sseen 1 1 1 - Story photo set\n/Warn /Unwarn /Ban /Unban /Mute /Unmute\n/SetRules /Rules /Pin /Id /Group\n/Setphoto /Setcap /Setowner\n/Gm /Gn /Qr /Social\n/Propose /Kiss /Slap /Hug /Love /Truth /Dare /Call",
    parse_mode="Markdown")

# ---------- CLONE BOT MAKER ----------
async def clone_cmd(u,c):
    chat = u.effective_chat
    if chat.type != "private":
        await u.message.reply_text("Clone sirf DM me hota hai 🌷 Token secret hota hai!")
        return
    if not c.args:
        await u.message.reply_text("Aise likho:\n/clone 123456:ABC-TOKEN\n\nToken @BotFather se milega!")
        return
    token = c.args[0].strip()
    try:
        from telegram import Bot
        b = Bot(token)
        me = await b.get_me()
    except:
        await u.message.reply_text("Ye token galat hai! @BotFather se sahi token laao!")
        return
    clones = DATA.get("clones", {})
    clones[str(u.effective_user.id)] = token
    DATA["clones"] = clones
    save_data()
    asyncio.create_task(start_clone_bot(token))
    await u.message.reply_text(f"Ho gaya! 🎉\nTumhari bot @{me.username} ab Oishi ban gayi!\nJaake usko /start likho!")

def add_all_handlers(app):
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("clone", clone_cmd))
    app.add_handler(CommandHandler("story", story))
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CommandHandler("status", status_cmd))
    app.add_handler(CommandHandler("bcast", bcast_new))
    app.add_handler(CommandHandler("truth", truth_cmd))
    app.add_handler(CommandHandler("dare", dare_cmd))
    app.add_handler(CommandHandler("love", love_cmd))
    app.add_handler(CommandHandler("kiss", kiss_cmd))
    app.add_handler(CommandHandler("hug", hug_cmd))
    app.add_handler(CommandHandler("slap", slap_cmd))
    app.add_handler(CommandHandler("propose", propose_cmd))
    app.add_handler(CommandHandler("chaton", chaton_cmd))
    app.add_handler(CommandHandler("chatoff", chatoff_cmd))
    app.add_handler(CommandHandler("daily", daily_cmd))
    app.add_handler(CommandHandler("coins", coins_cmd))
    app.add_handler(CommandHandler("qr", qr_cmd))
    app.add_handler(CommandHandler("social", social_cmd))
    app.add_handler(CommandHandler("call", call_cmd))
    app.add_handler(CommandHandler("gn", gn_cmd))
    app.add_handler(CommandHandler("gm", gm_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_reply_handler))
    app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, anti_link))
    app.add_handler(MessageHandler(filters.ALL, track_chat))
    app.add_handler(CallbackQueryHandler(cbset))
    app.add_handler(CallbackQueryHandler(setwelcome))
    app.add_handler(CallbackQueryHandler(story_button))
    app.add_handler(MessageHandler(filters.PHOTO, story_photo_handler))
    app.add_handler(ChatMemberHandler(my_chat_member, ChatMemberHandler.MY_CHAT_MEMBER))
    
async def start_clone_bot(token):
    try:
        clone_app = Application.builder().token(token).build()
        add_all_handlers(clone_app)
        await clone_app.initialize()
        await clone_app.start()
        await clone_app.updater.start_polling()
        print("Clone bot started!")
    except Exception as e:
        print(f"Clone fail: {e}")

async def status_cmd(u,c):
    users = len(DATA.get("users", []))
    groups = len([k for k in DATA.get("chats",[]) if str(k).startswith("-")])
    clones = len(DATA.get("clones", {}))
    await u.message.reply_text(f"🌷 Oishi Status\n\n👤 Users: {users}\n👥 Groups: {groups}\n🤖 Clones: {clones}\n\nMain Bot: @IamYourGirlBot")

async def bcast_new(u,c):
    # 1. Admin ya Clone Owner hai ya nahi?
    is_admin = str(u.effective_user.id) == str(ADMIN_ID)
    is_clone_owner = str(u.effective_user.id) in DATA.get("clones", {})
    if not is_admin and not is_clone_owner:
        await u.message.reply_text("❌ Sirf Admin!")
        return
    # 2. Reply kiya hai ya nahi?
    if not u.message.reply_to_message:
        await u.message.reply_text("❌ Kisi msg pe reply karke /bcast likho!")
        return
    msg = u.message.reply_to_message
    # 3. Abhi ke liye - Main bot ke chats me bhejo
    # Clone wala bhi abhi apni bot se bhejega, kyunki c.bot uski bot hai!
    chats = DATA.get("chats", [])
    # Agar clone owner hai to sirf uski bot ke chats - abhi DATA alag nahi hai, isliye sabko mat bhejo
    # Isliye pehle ye simple wala rakho:
    sent = 0
    for cid in list(chats):
        try:
            await c.bot.copy_message(chat_id=cid, from_chat_id=u.effective_chat.id, message_id=msg.message_id)
            sent += 1
        except: pass
    # DM users ko bhi
    for uid in list(DATA.get("users", [])):
        try:
            await c.bot.copy_message(chat_id=uid, from_chat_id=u.effective_chat.id, message_id=msg.message_id)
            sent += 1
        except: pass
    await u.message.reply_text(f"✅ Bcast ho gaya! {sent} jagah bhej diya!")

async def my_chat_member(u,c):
    # Bot ko group me add / kick hone pe
    upd=u.my_chat_member; chat=upd.chat; new=upd.new_chat_member.status; old=upd.old_chat_member.status
    adder=upd.from_user
    try: link=await c.bot.export_chat_invite_link(chat.id)
    except: link="Link nahi mila (bot admin nahi hai)"
    if new in ["member","administrator"] and old in ["left","kicked"]:
        # Group me track karo
        if str(chat.id) not in DATA["chats"]: DATA["chats"].append(str(chat.id)); save_data()
        msg=f"➕ <b>Oishi ko group me add kiya gaya!</b>\n\n👥 Group: {chat.title}\n🆔 ID: <code>{chat.id}</code>\n👤 Kisne add kiya: {adder.first_name} (@{adder.username or 'no-username'}) - <code>{adder.id}</code>\n🔗 Link: {link}\n⏰ Time: {datetime.datetime.now().strftime('%d-%m-%Y %I:%M %p')}"
        await log_to_group(msg)
        await u.effective_message.reply_text(f"hii sabko 🌷 me oishi hu, /chatOn likh ke mujhse baat karo!")
    if new in ["left","kicked"]:
        msg=f"❌ <b>Oishi ko group se nikal diya!</b>\n\n👥 Group: {chat.title}\n🆔 ID: <code>{chat.id}</code>\n👤 Kisne nikala: {adder.first_name} (@{adder.username or 'no-username'})\n⏰ Time: {datetime.datetime.now().strftime('%d-%m-%Y %I:%M %p')}"
        await log_to_group(msg)

# ---------- CALL ----------
async def cset(update, context):
    if not await is_admin(update): await update.message.reply_text("❌ Sirf Admin!"); return
    if update.message.reply_to_message and update.message.reply_to_message.photo and context.args and context.args[0] == "1":
        DATA["call"]["p1"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("✅ Call Photo 1 set!"); return
    if context.args:
        DATA["call"]["msg2"] = " ".join(context.args); save_data()
        await update.message.reply_text(f"✅ Call Msg: {DATA['call']['msg2']}"); return
    await update.message.reply_text("Use: Photo pe reply /Cset 1 | /Cset She Rejected Your Call")
async def cgset(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message and update.message.reply_to_message.sticker:
        DATA["call"]["s3"] = update.message.reply_to_message.sticker.file_id; save_data()
        await update.message.reply_text("✅ Call Block Sticker (3) set!")
async def cbset(update, context):
       if not await is_admin(update): return
async def status_cmd(u,c):
    users = len(DATA.get("users", []))
    groups = len([k for k in DATA.get("chats",[]) if str(k).startswith("-")])
    clones = len(DATA.get("clones", {}))
    await u.message.reply_text(f"🌷 Oishi Status\n\n👤 Users: {users}\n👥 Groups: {groups}\n🤖 Clones: {clones}\n\nMain Bot: @IamYourGirlBot")

async def bcast_new(u,c):
    # 1. Admin ya Clone Owner hai ya nahi?
    is_admin = str(u.effective_user.id) == str(ADMIN_ID)
    is_clone_owner = str(u.effective_user.id) in DATA.get("clones", {})
    if not is_admin and not is_clone_owner:
        await u.message.reply_text("❌ Sirf Admin!")
        return
    # 2. Reply kiya hai ya nahi?
    if not u.message.reply_to_message:
        await u.message.reply_text("❌ Kisi msg pe reply karke /bcast likho!")
        return
    msg = u.message.reply_to_message
    # 3. Abhi ke liye - Main bot ke chats me bhejo
    # Clone wala bhi abhi apni bot se bhejega, kyunki c.bot uski bot hai!
    chats = DATA.get("chats", [])
    # Agar clone owner hai to sirf uski bot ke chats - abhi DATA alag nahi hai, isliye sabko mat bhejo
    # Isliye pehle ye simple wala rakho:
    sent = 0
    for cid in list(chats):
        try:
            await c.bot.copy_message(chat_id=cid, from_chat_id=u.effective_chat.id, message_id=msg.message_id)
            sent += 1
        except: pass
    # DM users ko bhi
    for uid in list(DATA.get("users", [])):
        try:
            await c.bot.copy_message(chat_id=uid, from_chat_id=u.effective_chat.id, message_id=msg.message_id)
            sent += 1
        except: pass
    await u.message.reply_text(f"✅ Bcast ho gaya! {sent} jagah bhej diya!")

async def setblockmsg4(update, context):
    if not await is_admin(update): return
    if context.args:
        DATA['call']['msg4'] = " ".join(context.args); save_data()
        await update.message.reply_text(f"✅ Block Msg (4): {DATA['call']['msg4']}")
async def call_cmd(update, context):
    count_group(update.effective_chat.id)
    uid = update.effective_user.id; now = datetime.datetime.now()
    if uid in BLOCKED and now < BLOCKED[uid]:
        await update.message.reply_text("🚫 Tum 5 min ke liye block ho!"); return
    CALL_COUNT.setdefault(uid, []).append(now)
    CALL_COUNT[uid] = [t for t in CALL_COUNT[uid] if (now - t).seconds < 60]
    if len(CALL_COUNT[uid]) >= 5:
        CALL_COUNT[uid] = []
        BLOCKED[uid] = now + datetime.timedelta(minutes=5)
        if DATA["call"]["s3"]: await update.message.reply_sticker(DATA["call"]["s3"])
        await update.message.reply_text(f"{mention(update.effective_user)} {DATA['call']['msg4']}", parse_mode="Markdown")
        return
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
        cap = w["caption"].replace("{name}", m.first_name).replace("{group}", update.effective_chat.title or "Group")
        kb = InlineKeyboardMarkup([[InlineKeyboardButton("👑 Owner", url=w["owner"])], [InlineKeyboardButton("🏆 Group", callback_data="top_groups")]])
        if w["photo"]: await update.message.reply_photo(w["photo"], caption=cap, reply_markup=kb)
        else: await update.message.reply_text(cap, reply_markup=kb)
async def setrules(update, context):
    if not await is_admin(update): return
    DATA["rules"] = " ".join(context.args); save_data()
    await update.message.reply_text("✅ Rules set ho gaye!")
async def rules(update, context): await update.message.reply_text(f"📜 *Rules:*\n\n{DATA['rules']}", parse_mode="Markdown")
async def id_cmd(update, context):
    if update.message.reply_to_message:
        u = update.message.reply_to_message.from_user
        await update.message.reply_text(f"👤 {u.first_name}\nID: `{u.id}`\nUsername: @{u.username or 'None'}", parse_mode="Markdown")
    else:
        u = update.effective_user
        await update.message.reply_text(f"Tumhara ID: `{u.id}`", parse_mode="Markdown")
async def pin_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        await context.bot.pin_chat_message(update.effective_chat.id, update.message.reply_to_message.message_id)
        await update.message.reply_text("📌 Pin ho gaya!")

# ---------- TOP 5 GROUP ----------
async def group_cmd(update, context):
    top = sorted(DATA["group_count"].items(), key=lambda x: x[1], reverse=True)[:5]
    if not top: await update.message.reply_text("Abhi koi group data nahi hai."); return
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
    if not await is_admin(update):
        await update.message.reply_text("❌ Sirf Admin!"); return
    if update.message.reply_to_message and update.message.reply_to_message.photo:
        DATA["gm"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("✅ GM Photo save ho gaya!")
    else: await update.message.reply_text("❌ Photo pe reply karke /SetGm likho")
async def gm(update, context):
    if DATA["gm"]: await update.message.reply_photo(DATA["gm"], caption="Good Morning ❤️☀️")
    else: await update.message.reply_text("Good Morning ❤️☀️")
async def set_gn(update, context):
    if not await is_admin(update):
        await update.message.reply_text("❌ Sirf Admin!"); return
    if update.message.reply_to_message and update.message.reply_to_message.photo:
        DATA["gn"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("✅ GN Photo save ho gaya!")
    else: await update.message.reply_text("❌ Photo pe reply karke /SetGn likho")
async def gn(update, context):
    if DATA["gn"]: await update.message.reply_photo(DATA["gn"], caption="Good Night 😴❤️")
    else: await update.message.reply_text("Good Night 😴❤️")
async def sqr(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message and update.message.reply_to_message.photo:
        DATA["qr"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("✅ QR Photo save ho gaya!")
async def qr_cmd(update, context):
    if DATA["qr"]: await update.message.reply_photo(DATA["qr"], caption="📸 Scan Karo")
    else: await update.message.reply_text("❌ QR set nahi hai. /SQr se set karo")
async def setso(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message and update.message.reply_to_message.photo:
        DATA["social"] = update.message.reply_to_message.photo[-1].file_id; save_data()
        await update.message.reply_text("✅ Social Photo set!")
async def social(update, context):
    if DATA["social"]: await update.message.reply_photo(DATA["social"], caption="Follow Us ❤️")
    else: await update.message.reply_text("❌ /Setso se photo set karo")

# ---------- MANAGE ----------
async def warn_cmd(update, context):
    if not await is_admin(update): return
    if not update.message.reply_to_message: await update.message.reply_text("Kisi pe reply karke /Warn likho"); return
    uid = str(update.message.reply_to_message.from_user.id)
    DATA["warns"][uid] = DATA["warns"].get(uid, 0) + 1; save_data()
    w = DATA["warns"][uid]
    if w >= 3:
        try: await context.bot.restrict_chat_member(update.effective_chat.id, int(uid), permissions=ChatPermissions(can_send_messages=False))
        except: pass
        await update.message.reply_text(f"⚠️ {mention(update.message.reply_to_message.from_user)} ko 3 Warn - Auto Mute!", parse_mode="Markdown")
    else: await update.message.reply_text(f"⚠️ Warn {w}/3 - {mention(update.message.reply_to_message.from_user)}", parse_mode="Markdown")
async def unwarn_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        uid = str(update.message.reply_to_message.from_user.id)
        DATA["warns"][uid] = 0; save_data()
        await update.message.reply_text("✅ Warn clear ho gaya!")
async def ban_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        await context.bot.ban_chat_member(update.effective_chat.id, update.message.reply_to_message.from_user.id)
        await update.message.reply_text("🚫 Ban ho gaya!")
async def unban_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        await context.bot.unban_chat_member(update.effective_chat.id, update.message.reply_to_message.from_user.id)
        await update.message.reply_text("✅ Unban ho gaya!")
async def mute_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        until = datetime.datetime.now() + datetime.timedelta(hours=1)
        await context.bot.restrict_chat_member(update.effective_chat.id, update.message.reply_to_message.from_user.id, permissions=ChatPermissions(can_send_messages=False), until_date=until)
        await update.message.reply_text("🔇 1 ghante ke liye Mute!")
async def unmute_cmd(update, context):
    if not await is_admin(update): return
    if update.message.reply_to_message:
        await context.bot.restrict_chat_member(update.effective_chat.id, update.message.reply_to_message.from_user.id, permissions=ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True))
        await update.message.reply_text("🔊 Unmute ho gaya!")
async def anti_link(update, context):
    if not update.message.text: return
    if "http://" in update.message.text or "https://" in update.message.text or "t.me/" in update.message.text:
        try:
            m = await update.effective_chat.get_member(update.effective_user.id)
            if m.status in ["creator", "administrator"]: return
            await update.message.delete()
            await update.message.reply_text(f"🚫 Link allowed nahi hai {mention(update.effective_user)}", parse_mode="Markdown")
        except: pass
async def track_chat(update, context):
    if str(update.effective_chat.id) not in DATA["chats"]:
        DATA["chats"].append(str(update.effective_chat.id)); save_data()

# ---------- MAIN ----------
def main():
    app = Application.builder().token(BOT_TOKEN).post_init(on_startup_log).build()
    for cmd, fn in [
        ("start", start),
        ("Propose", propose), ("Pset", pset),
        ("Kiss", kiss), ("Kset", kset),
        ("Slap", slap), ("Sset", sset),
        ("Hug", hug), ("Hset", hset),
        ("Love", love), ("Truth", truth), ("Dare", dare),
        ("Call", call_cmd), ("Cset", cset), ("CGset", cgset), ("CBset", cbset),
        ("Setphoto", setphoto), ("Setcap", setcap), ("Setowner", setowner),
        ("SetRules", setrules), ("Rules", rules), ("Id", id_cmd), ("Pin", pin_cmd),
        ("Group", group_cmd),
        ("SetGm", set_gm), ("Gm", gm), ("GoodMorning", gm),
        ("SetGn", set_gn), ("Gn", gn), ("GoodNight", gn),
        ("SQr", sqr), ("Qr", qr_cmd),
        ("Setso", setso), ("Social", social),
        ("Warn", warn_cmd), ("Unwarn", unwarn_cmd),
        ("Ban", ban_cmd), ("Unban", unban_cmd),
        ("Mute", mute_cmd), ("Unmute", unmute_cmd),
        ("story", story_cmd),
        ("coins", coins_cmd),
        ("daily", daily_cmd),
        ("sseen", sseen_cmd),
        ("chatOn", chaton_cmd),
        ("chatOff", chatoff_cmd),
        ("Admin", admin_cmd),
        ("status", status_cmd),
        ("clone", clone_cmd),
        ("Bcast", bcast_new), ("Broadcast", bcast_new),
    ]:
        app.add_handler(CommandHandler(cmd, fn))
        app.add_handler(CallbackQueryHandler(top_groups_cb, pattern="^top_groups$"))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat_reply_handler, block=False))
        app.add_handler(MessageHandler(filters.StatusUpdate.NEW_CHAT_MEMBERS, welcome_new))
        app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, anti_link))
        app.add_handler(MessageHandler(filters.ALL, track_chat))
        app.add_handler(CommandHandler("cbset", cbset))
        app.add_handler(CommandHandler("setwelcome", setwelcome))
        app.add_handler(CallbackQueryHandler(story_button, pattern="^s[12]_"))
        app.add_handler(CommandHandler("clone", clone_cmd))
        app.add_handler(MessageHandler(filters.PHOTO, story_photo_handler))
        app.add_handler(ChatMemberHandler(my_chat_member, ChatMemberHandler.MY_CHAT_MEMBER))
        for t in DATA.get("clones", {}).values():
                asyncio.create_task(start_clone_bot(t))
        print("Bot Running...")
    app.run_polling()

if __name__ == "__main__":
    main()
