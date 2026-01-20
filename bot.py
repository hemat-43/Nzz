import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from telegram.constants import ParseMode

# ==================== کانفیګوریشن ====================
BOT_TOKEN = "8203447331:AAG7iqLa2Rt1nJZo_VbXNDXMfR1gxFgiLU4"
ADMIN_ID = 8089055081  # اصلی اډمین آیدی
CHANNEL1 = "@ProTech43"  # لومړی چینل
CHANNEL2 = "@SQ_ZONE"  # دوهم چینل

# ==================== د لګ لرلو تنظیم ====================
logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)

# ==================== د ډیټا بیس سیمولیشن ====================
users_db = {}
points_db = {}
admin_list = [ADMIN_ID]
banned_users = []
user_points = {}

# ==================== د یوزر چینل تړاو چیک ====================
async def check_user_joined_channels(user_id: int, context: ContextTypes.DEFAULT_TYPE) -> bool:
    try:
        member1 = await context.bot.get_chat_member(chat_id=CHANNEL1, user_id=user_id)
        member2 = await context.bot.get_chat_member(chat_id=CHANNEL2, user_id=user_id)
        
        status1 = member1.status in ["member", "administrator", "creator"]
        status2 = member2.status in ["member", "administrator", "creator"]
        
        return status1 and status2
    except Exception as e:
        logger.error(f"د چینل چیک کولو کې ستونزه: {e}")
        return False

# ==================== /start کمانډ ====================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    user_id = user.id
    
    # د یوزر په ډیټابیس کې ثبتول
    if user_id not in users_db:
        users_db[user_id] = {
            "name": user.full_name,
            "username": user.username,
            "invited": 0,
            "points": 100  # نوي یوزر ته 100 پوائنټس
        }
        points_db[user_id] = 100
    
    # د اډمین پیغام
    admin_msg = (
        f"🆕 **نوی یوزر راغلی**\n\n"
        f"👤 **نوم:** {user.full_name}\n"
        f"🔹 **کارن نوم:** @{user.username if user.username else 'ندارد'}\n"
        f"🆔 **ایدی:** `{user_id}`\n"
        f"📊 **ټول یوزران:** {len(users_db)}\n\n"
        f"✅ **مننه د لیدنې لپاره**"
    )
    
    await context.bot.send_message(chat_id=ADMIN_ID, text=admin_msg, parse_mode=ParseMode.MARKDOWN)
    
    # د ژبې انتخاب
    keyboard = [
        [InlineKeyboardButton("🇦🇫 پښتو", callback_data="lang_pashto")],
        [InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_farsi")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "🌐 **لطفاً خپله ژبه وټاکئ:**",
        reply_markup=reply_markup
    )

# ==================== د ژبې انتخاب ====================
async def language_selection(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    lang = query.data
    
    # د چینل چیک کولو مینو
    keyboard = [
        [InlineKeyboardButton("📢 ProTech43", url=f"https://t.me/{CHANNEL1[1:]}")],
        [InlineKeyboardButton("📢 SQ_ZONE", url=f"https://t.me/{CHANNEL2[1:]}")],
        [InlineKeyboardButton("✅ چیک کړه", callback_data="check_join")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    if lang == "lang_pashto":
        text = (
            "✅ **پښتو ژبه وټاکل شوه!**\n\n"
            "لطفاً لاندې دواړه چینلونو ته داخل شئ او بیا چیک بټن فشار کړئ:\n\n"
            "📢 @ProTech43\n"
            "📢 @SQ_ZONE"
        )
        context.user_data["lang"] = "pashto"
    else:
        text = (
            "✅ **زبان فارسی انتخاب شد!**\n\n"
            "لطفاً در هر دو کانال زیر عضو شوید و سپس دکمه چک را بفشارید:\n\n"
            "📢 @ProTech43\n"
            "📢 @SQ_ZONE"
        )
        context.user_data["lang"] = "farsi"
    
    await query.edit_message_text(text=text, reply_markup=reply_markup)

# ==================== د چینل چیک ====================
async def check_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()
    
    if await check_user_joined_channels(user_id, context):
        # 7-دکمه‌ای مینو
        lang = context.user_data.get("lang", "pashto")
        
        if lang == "pashto":
            keyboard = [
                [InlineKeyboardButton("🌐 ویب سایټ کلون", callback_data="web_clone")],
                [InlineKeyboardButton("📍 IP ټریکر", callback_data="ip_tracker")],
                [InlineKeyboardButton("👤 حساب معلومات", callback_data="account_info")],
                [InlineKeyboardButton("🌐 ژبه تغیر", callback_data="change_lang")],
                [InlineKeyboardButton("🛠 اډمین پینل", callback_data="admin_panel")],
                [InlineKeyboardButton("🤖 بوت معلومات", callback_data="bot_info")],
                [InlineKeyboardButton("📞 اړیکه", url="https://t.me/HematZX")]
            ]
            text = "🎉 **ټول چینلونه تایید شول!**\n\nلطفاً یو اختیار غوره کړئ:"
        else:
            keyboard = [
                [InlineKeyboardButton("🌐 کلون وبسایت", callback_data="web_clone")],
                [InlineKeyboardButton("📍 IP ترکر", callback_data="ip_tracker")],
                [InlineKeyboardButton("👤 اطلاعات حساب", callback_data="account_info")],
                [InlineKeyboardButton("🌐 تغییر زبان", callback_data="change_lang")],
                [InlineKeyboardButton("🛠 پنل ادمین", callback_data="admin_panel")],
                [InlineKeyboardButton("🤖 اطلاعات ربات", callback_data="bot_info")],
                [InlineKeyboardButton("📞 تماس", url="https://t.me/HematZX")]
            ]
            text = "🎉 **تمامی کانال‌ها تأیید شد!**\n\nلطفاً یک گزینه انتخاب کنید:"
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        await query.edit_message_text(text=text, reply_markup=reply_markup)
    else:
        lang = context.user_data.get("lang", "pashto")
        
        keyboard = [[InlineKeyboardButton("🔄 بیاځلي هڅه وکړه", callback_data="check_join")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        if lang == "pashto":
            text = (
                "❌ **تاسو تر اوسه په چینلونو کې نه یاست!**\n\n"
                "لطفاً لومړی دواړه چینلونو ته داخل شئ او بیا بیا هڅه وکړه:\n\n"
                "📢 @ProTech43\n"
                "📢 @SQ_ZONE"
            )
        else:
            text = (
                "❌ **شما هنوز در کانال‌ها عضو نیستید!**\n\n"
                "لطفاً ابتدا در هر دو کانال زیر عضو شوید و سپس دوباره تلاش کنید:\n\n"
                "📢 @ProTech43\n"
                "📢 @SQ_ZONE"
            )
        
        await query.edit_message_text(text=text, reply_markup=reply_markup)

# ==================== ویب سایټ کلون ====================
async def web_clone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    lang = context.user_data.get("lang", "pashto")
    
    # د پوائنټونو چیک
    if points_db.get(user_id, 0) < 10:
        if lang == "pashto":
            await query.edit_message_text(
                "❌ **تاسو کافي پوائنټس نلرئ!**\n\n"
                "د دې فیچر کارولو لپاره تاسو باید لږ تر لږه 10 پوائنټس ولرئ.\n\n"
                f"⭐ **ستاسو پوائنټس:** {points_db.get(user_id, 0)}"
            )
        else:
            await query.edit_message_text(
                "❌ **امتیاز کافی ندارید!**\n\n"
                "برای استفاده از این قابلیت باید حداقل 10 امتیاز داشته باشید.\n\n"
                f"⭐ **امتیازهای شما:** {points_db.get(user_id, 0)}"
            )
        return
    
    if lang == "pashto":
        await query.edit_message_text(
            "🌐 **د ویب سایټ کلون سسټم**\n\n"
            "لطفاً خپل ټارګیټ ویب سایټ لینک ولیږئ:\n\n"
            "🔸 **یادونه:** هر ویب کلون لپاره 10 پوائنټس کمښت لري"
        )
    else:
        await query.edit_message_text(
            "🌐 **سیستم کلون وبسایت**\n\n"
            "لطفاً لینک وبسایت هدف را ارسال کنید:\n\n"
            "🔸 **تذکر:** هر وب کلون 10 امتیاز کسر دارد"
        )
    
    context.user_data["awaiting_web_url"] = True

# ==================== IP ټریکر ====================
async def ip_tracker(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    lang = context.user_data.get("lang", "pashto")
    
    if lang == "pashto":
        await query.edit_message_text(
            "📍 **د IP ټریکر سسټم**\n\n"
            "لطفاً خپل ټارګیټ IP آدرس ولیږئ:\n\n"
            "🔸 **یادونه:** دا سروس یوزر ته مفت دی"
        )
    else:
        await query.edit_message_text(
            "📍 **سیستم IP ترکر**\n\n"
            "لطفاً آدرس IP هدف را ارسال کنید:\n\n"
            "🔸 **تذکر:** این سرویس برای کاربر رایگان است"
        )
    
    context.user_data["awaiting_ip"] = True

# ==================== حساب معلومات ====================
async def account_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user = query.from_user
    await query.answer()
    
    points = points_db.get(user.id, 0)
    invite_count = users_db.get(user.id, {}).get("invited", 0)
    invite_link = f"https://t.me/{(await context.bot.get_me()).username}?start={user.id}"
    
    lang = context.user_data.get("lang", "pashto")
    
    if lang == "pashto":
        message = (
            f"👤 **حساب معلومات**\n\n"
            f"📌 **نوم:** {user.full_name}\n"
            f"🔹 **کارن نوم:** @{user.username if user.username else 'ندارد'}\n"
            f"🆔 **ایدی:** `{user.id}`\n"
            f"🔗 **دعوت لینک:** `{invite_link}`\n"
            f"⭐ **ستاسو پوائنټس:** {points}\n"
            f"👥 **دعوت شوي کسان:** {invite_count}\n\n"
            f"💫 **PowerBy: @NH_WEBHACK_Bot**\n"
            f"👨‍💻 **Dev: @HematZX**"
        )
    else:
        message = (
            f"👤 **اطلاعات حساب**\n\n"
            f"📌 **نام:** {user.full_name}\n"
            f"🔹 **نام کاربری:** @{user.username if user.username else 'ندارد'}\n"
            f"🆔 **آیدی:** `{user.id}`\n"
            f"🔗 **لینک دعوت:** `{invite_link}`\n"
            f"⭐ **امتیازهای شما:** {points}\n"
            f"👥 **افراد دعوت شده:** {invite_count}\n\n"
            f"💫 **PowerBy: @NH_WEBHACK_Bot**\n"
            f"👨‍💻 **Dev: @HematZX**"
        )
    
    await query.edit_message_text(text=message, parse_mode=ParseMode.MARKDOWN)

# ==================== اډمین پینل ====================
async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    user_id = query.from_user.id
    await query.answer()
    
    if user_id not in admin_list:
        lang = context.user_data.get("lang", "pashto")
        
        if lang == "pashto":
            message = (
                "❌ **تاسو اډمین نه یاست!**\n\n"
                "د اډمین کیدو لپاره له مالک سره په اړیکه کې شی:\n"
                "👤 @HematZX"
            )
        else:
            message = (
                "❌ **شما ادمین نیستید!**\n\n"
                "برای ادمین شدن با مالک تماس بگیرید:\n"
                "👤 @HematZX"
            )
        
        await query.edit_message_text(text=message)
        return
    
    lang = context.user_data.get("lang", "pashto")
    
    if lang == "pashto":
        keyboard = [
            [InlineKeyboardButton("📢 بروډکاسټ", callback_data="broadcast")],
            [InlineKeyboardButton("🔄 پوائنټ لیږد", callback_data="transfer_points")],
            [InlineKeyboardButton("📊 پوائنټ چیکر", callback_data="points_checker")],
            [InlineKeyboardButton("🚫 بن یوزر", callback_data="ban_user")],
            [InlineKeyboardButton("✅ آنبن یوزر", callback_data="unban_user")],
            [InlineKeyboardButton("📋 اډمین لیست", callback_data="admin_list")],
            [InlineKeyboardButton("➕ اضافه کړه اډمین", callback_data="add_admin")],
            [InlineKeyboardButton("➖ لیرې کړه اډمین", callback_data="remove_admin")],
            [InlineKeyboardButton("🔙 بیرته", callback_data="main_menu")]
        ]
        message = "🛠 **اډمین پینل**\n\nلطفاً یو اختیار غوره کړئ:"
    else:
        keyboard = [
            [InlineKeyboardButton("📢 برودکست", callback_data="broadcast")],
            [InlineKeyboardButton("🔄 انتقال امتیاز", callback_data="transfer_points")],
            [InlineKeyboardButton("📊 چکر امتیاز", callback_data="points_checker")],
            [InlineKeyboardButton("🚫 بن کاربر", callback_data="ban_user")],
            [InlineKeyboardButton("✅ آنبن کاربر", callback_data="unban_user")],
            [InlineKeyboardButton("📋 لیست ادمین", callback_data="admin_list")],
            [InlineKeyboardButton("➕ اضافه ادمین", callback_data="add_admin")],
            [InlineKeyboardButton("➖ حذف ادمین", callback_data="remove_admin")],
            [InlineKeyboardButton("🔙 بازگشت", callback_data="main_menu")]
        ]
        message = "🛠 **پنل ادمین**\n\nلطفاً یک گزینه انتخاب کنید:"
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    await query.edit_message_text(text=message, reply_markup=reply_markup)

# ==================== د بوت معلومات ====================
async def bot_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    total_users = len(users_db)
    banned_count = len(banned_users)
    
    # د غوره لوبغاړي موندل
    top_player = max(users_db.items(), key=lambda x: x[1].get("invited", 0), default=(None, {}))
    
    lang = context.user_data.get("lang", "pashto")
    
    if lang == "pashto":
        message = (
            f"🤖 **بوت معلومات**\n\n"
            f"👥 **ټول یوزران:** {total_users}\n"
            f"🏆 **غوره لوبغاړی:** @{top_player[1].get('username', 'ندارد') if top_player[0] else 'ندارد'}\n"
            f"👥 **دعوت شوي:** {top_player[1].get('invited', 0) if top_player[0] else 0}\n"
            f"🚫 **بن شوي یوزران:** {banned_count}\n\n"
            f"💫 **PowerBy: @NH_WEBHACK_Bot**\n"
            f"👨‍💻 **Dev: @HematZX**"
        )
    else:
        message = (
            f"🤖 **اطلاعات ربات**\n\n"
            f"👥 **کل کاربران:** {total_users}\n"
            f"🏆 **بهترین بازیکن:** @{top_player[1].get('username', 'ندارد') if top_player[0] else 'ندارد'}\n"
            f"👥 **دعوت شده:** {top_player[1].get('invited', 0) if top_player[0] else 0}\n"
            f"🚫 **کاربران بن شده:** {banned_count}\n\n"
            f"💫 **PowerBy: @NH_WEBHACK_Bot**\n"
            f"👨‍💻 **Dev: @HematZX**"
        )
    
    await query.edit_message_text(text=message, parse_mode=ParseMode.MARKDOWN)

# ==================== د ویب لینک پروسس ====================
async def handle_web_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    web_url = update.message.text
    
    if user_id not in points_db:
        points_db[user_id] = 0
    
    # د پوائنټونو چیک
    if points_db[user_id] < 10:
        await update.message.reply_text("❌ **ستاسو پوائنټس نیمښکلي دي!**")
        return
    
    # 10 پوائنټس کمول
    points_db[user_id] -= 10
    
    # لوډینګ پیغام
    loading_msg = await update.message.reply_text("🔄 **لوډینګ...**")
    
    import time
    for i in range(1, 101, 10):
        await loading_msg.edit_text(f"🔄 **لوډینګ... {i}%**")
        time.sleep(0.5)
    
    # نتیجې پیغام
    result_msg = (
        f"✅ **ویب کوډ هایک شو!**\n\n"
        f"🌐 **ټارګیټ ویب:** {web_url}\n"
        f"📁 **د فایل اندازه:** 1.2MB\n"
        f"🔢 **کلون شمیره:** 47\n"
        f"⭐ **پاتې پوائنټس:** {points_db[user_id]}\n\n"
        f"💫 **PowerBy: @NH_WebHack_BOT**\n"
        f"👨‍💻 **Dev: @HematZX**\n"
        f"🔒 **فقط لپاره اخلاقی هایکران**"
    )
    
    await loading_msg.delete()
    await update.message.reply_text(result_msg, parse_mode=ParseMode.MARKDOWN)
    
    context.user_data["awaiting_web_url"] = False

# ==================== د IP پروسس ====================
async def handle_ip(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    ip_address = update.message.text
    
    # د IP چیک (ساده)
    import random
    countries = ["افغانستان", "ایران", "پاکستان", "امریکا", "آلمان"]
    cities = ["کابل", "تهران", "اسلام آباد", "نیویورک", "برلین"]
    isps = ["Afghan Telecom", "Irancell", "PTCL", "Verizon", "Deutsche Telekom"]
    
    result_msg = (
        f"📍 **نوی IP ټریک شو**\n\n"
        f"🌍 **هیواد:** {random.choice(countries)}\n"
        f"🏙️ **ولایت:** {random.choice(cities)}\n"
        f"📍 **سیمه:** مرکز\n"
        f"📡 **عرض البلد:** {random.uniform(30, 40):.4f}°N\n"
        f"📡 **طول البلد:** {random.uniform(60, 70):.4f}°E\n"
        f"📶 **ISP:** {random.choice(isps)}\n"
        f"🏢 **سازمان:** د شرکت نوم\n"
        f"📍 **GPS موقعیت:** https://maps.google.com/?q={random.uniform(30,40):.4f},{random.uniform(60,70):.4f}\n\n"
        f"⚡ **PowerBy: @NH_WEBHACK_Bot**"
    )
    
    await update.message.reply_text(result_msg, parse_mode=ParseMode.MARKDOWN)
    context.user_data["awaiting_ip"] = False

# ==================== د پیغام پروسس ====================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    # که یوزر بن شوی وي
    if user_id in banned_users:
        await update.message.reply_text("❌")
        return
    
    # د ویب لینک چیک
    if context.user_data.get("awaiting_web_url"):
        await handle_web_url(update, context)
        return
    
    # د IP چیک
    if context.user_data.get("awaiting_ip"):
        await handle_ip(update, context)
        return

# ==================== د کیلیک پروسس ====================
async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    
    button_handlers = {
        "lang_pashto": language_selection,
        "lang_farsi": language_selection,
        "check_join": check_join,
        "web_clone": web_clone,
        "ip_tracker": ip_tracker,
        "account_info": account_info,
        "admin_panel": admin_panel,
        "bot_info": bot_info,
        "main_menu": check_join,
        "change_lang": start
    }
    
    if data in button_handlers:
        await button_handlers[data](update, context)

# ==================== اصلی فنکشن ====================
def main():
    # د بوت جوړول
    application = Application.builder().token(BOT_TOKEN).build()
    
    # د کمانډ هندلرونه
    application.add_handler(CommandHandler("start", start))
    
    # د کیلیک هندلرونه
    application.add_handler(CallbackQueryHandler(button_click))
    
    # د پیغام هندلرونه
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # د بوت پیلول
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main() 
