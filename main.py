import os
import json
import asyncio
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from telegram import ReplyKeyboardMarkup
from telegram.ext import MessageHandler,filters
from ai_helper import find_questions_with_ai

load_dotenv()
TOKEN=os.getenv("BOT_TOKEN")
def load_knowledge_base():
    with open("knowledge_base.json","r",encoding="utf-8") as file:
        return json.load(file)
def find_answer(question):
    knowledge_base=load_knowledge_base()

    for item in knowledge_base:
        if question.lower().strip()==item["question"].lower().strip():
            return item["answer"]
    return None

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
        answer=find_answer(text)
        if answer is None:
            try:
                knowledge_base=load_knowledge_base()

                answer=await asyncio.wait_for(
                    asyncio.to_thread(
                        find_questions_with_ai,
                        text,
                        knowledge_base
                    ),
                    timeout=10
                )
            except Exception as error:
                print("Ошибка Gemini:",type(error).__name__)
                answer=None
        if answer is None:
            answer = (
                "К сожалению, я не нашёл ответа. "
                "Попробуй задать вопрос иначе "
                "или обратись к организатору ESTIEM."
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
