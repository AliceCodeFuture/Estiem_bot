import os

from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from telegram import ReplyKeyboardMarkup
from telegram.ext import MessageHandler,filters

load_dotenv()
TOKEN=os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard=[
        ["📖 Об ESTIEM", "📅 Мероприятия"],
        ["🎟 Записаться", "✉️ Связь с организатором"]
    ]
    reply_markup=ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )
    await update.message.reply_text("Привет! 👋 Я Estiem bot.\n"
                                    "Помогу узнать о мероприятиях ESTIEM "
                                    "и записаться на участие!\n\n"
                                    "Выбери нужный раздел:",
                                    reply_markup=reply_markup)

async def handle_message(update: Update,context: ContextTypes.DEFAULT_TYPE):
    text=update.message.text

    if text=="📖 Об ESTIEM":
        answer=(
            "ESTIEM — европейская студенческая организация, "
            "объединяющая студентов, интересующихся инженерией "
            "и менеджментом."
        )
    elif text=="🎟 Записаться":
        answer=(
            "🎟 Здесь ты сможешь записаться "
            "на интересующее мероприятие.\n"
            "Функция регистрации пока разрабатывается."
        )
    elif text=="✉️ Связь с организатором":
        answer=(
            "✉️ Здесь можно будет оставить обращение "
            "для организатора ESTIEM."
        )
    else:
        answer=(
            "Я пока не знаю ответа на этот вопрос. "
            "Попробуй выбрать один из разделов меню."
        )
    await update.message.reply_text(answer)

def main():
    if not TOKEN:
        raise ValueError("Не найден BOT_TOKEN в файле .env")
    app=ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start",start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Estiem bot запущен!")
    app.run_polling()

if __name__=="__main__":
    main()
