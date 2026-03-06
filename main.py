import os
from fastapi import FastAPI, Request
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

BOT_TOKEN = os.getenv("8679533142:AAH-wO92BXRthG0cjkt1buRfFQ_Mje2MZQk")
ADMIN_IDS = [int(x) for x in os.getenv("7947761640","").split(",") if x]

app = FastAPI()
bot = Application.builder().token(BOT_TOKEN).build()

waiting = set()

def menu():
    keyboard = [
        [InlineKeyboardButton("عن المنصة", callback_data="about")],
        [InlineKeyboardButton("طريقة التسجيل", callback_data="signup")],
        [InlineKeyboardButton("طريقة الطلب", callback_data="order")],
        [InlineKeyboardButton("طرق الدفع", callback_data="pay")],
        [InlineKeyboardButton("الشحن والتوصيل", callback_data="ship")],
        [InlineKeyboardButton("تواصل معنا", callback_data="contact")]
    ]
    return InlineKeyboardMarkup(keyboard)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أهلاً بك في بوت الدعم 👋\nاختر من القائمة:",
        reply_markup=menu()
    )

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "about":
        await query.message.reply_text("هذه منصة تقدم خدماتنا للعملاء بسهولة.")

    if query.data == "signup":
        await query.message.reply_text("للتسجيل قم بإنشاء حساب داخل المنصة.")

    if query.data == "order":
        await query.message.reply_text("اختر الخدمة ثم أكمل الطلب.")

    if query.data == "pay":
        await query.message.reply_text("طرق الدفع تظهر أثناء الطلب.")

    if query.data == "ship":
        await query.message.reply_text("الشحن يتم حسب المدة الموضحة في المنصة.")

    if query.data == "contact":
        waiting.add(query.from_user.id)
        await query.message.reply_text("اكتب رسالتك الآن وسيتم إرسالها للدعم.")

async def message(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.message.from_user

    if user.id in waiting:

        text = update.message.text

        for admin in ADMIN_IDS:
            await context.bot.send_message(
                admin,
                f"رسالة دعم جديدة\n\n"
                f"الاسم: {user.first_name}\n"
                f"الرسالة:\n{text}"
            )

        await update.message.reply_text("تم إرسال رسالتك بنجاح")
        waiting.remove(user.id)

bot.add_handler(CommandHandler("start", start))
bot.add_handler(CallbackQueryHandler(buttons))
bot.add_handler(MessageHandler(filters.TEXT, message))

@app.post("/webhook")
async def webhook(req: Request):
    data = await req.json()
    update = Update.de_json(data, bot.bot)
    await bot.process_update(update)
    return {"ok": True}

@app.get("/")
def home():
    return {"status": "bot running"}