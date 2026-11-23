import os
import json
import asyncio
import logging
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from telegram import ReplyKeyboardMarkup
from telegram.ext import MessageHandler,filters
from ai_helper import find_questions_with_ai,classify_message
from registration import registration_handler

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
def load_events():
    with open("events.json","r",encoding="utf-8") as file:
        return json.load(file)

def get_events_text():
    events=load_events()

    if not events:
        return "📅 Пока мероприятий нет"
    result="📅 Ближайшие мероприятия ESTIEM:\n\n"

    for event in events:
        result+=(
            f"🎯 {event['title']}\n"
            f"📆 Дата: {event['date']}\n"
            f"🕒 Время: {event['time']}\n"
            f"📍 Место: {event['place']}\n"
            f"📝 {event['description']}\n\n"
        )
    return result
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
    message=update.effective_message

    if message is None or message.text is None:
        return
    text=message.text

    if text=="📖 Об ESTIEM":
        answer=(
            "ESTIEM — европейская студенческая организация, "
            "объединяющая студентов, интересующихся инженерией "
            "и менеджментом."
        )
    elif text=="📅 Мероприятия":
        answer=get_events_text()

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
        if any(word in text.lower() for word in
               ["записаться", "зарегистрироваться", "хочу на квиз"]):
            category = "request"

        elif any(word in text.lower() for word in
                 ["жалоба", "пожаловаться", "не понравилось"]):
            category = "complaint"

        else:
            try:
                category = await asyncio.wait_for(
                    asyncio.to_thread(classify_message, text),
                    timeout=10
                )

            except Exception as error:
                print("Ошибка Gemini:", repr(error))

                answer = find_answer(text)

                if answer is None:
                    answer = (
                        "⚠️ Нейросеть временно недоступна. "
                        "Попробуй повторить вопрос позже."
                    )

                await message.reply_text(answer)
                return

        if category == "question":
            answer = find_answer(text)

            if answer is None:
                try:
                    knowledge_base = load_knowledge_base()

                    answer = await asyncio.wait_for(
                        asyncio.to_thread(
                            find_questions_with_ai,
                            text,
                            knowledge_base
                        ),
                        timeout=10
                    )
                except Exception as error:
                    print("Ошибка поиска:", type(error).__name__)
                    answer = None

            if answer is None:
                answer = "Не удалось найти ответ. Обратись к организатору ESTIEM."

        elif category == "request":
            answer = (
                "🎟 Ты хочешь записаться на мероприятие!\n"
                "Скоро здесь появится форма регистрации."
            )

        elif category == "complaint":
            answer = (
                "✉️ Мне жаль, что возникла проблема.\n"
                "Твоё обращение необходимо передать организатору."
            )

        else:
            answer = (
                "Я помогаю с вопросами об ESTIEM.\n"
                "Попробуй задать вопрос о клубе или мероприятиях."
            )

    await message.reply_text(answer)

async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logging.error(
        "Ошибка Telegram:",
        exc_info=context.error
    )

def main():
    if not TOKEN:
        raise ValueError("Не найден BOT_TOKEN в файле .env")
    app = (
        ApplicationBuilder()
        .token(TOKEN)
        .connect_timeout(20)
        .read_timeout(20)
        .write_timeout(20)
        .pool_timeout(20)
        .build()
    )
    app.add_handler(CommandHandler("start",start))
    app.add_handler(registration_handler)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_error_handler(error_handler)
    print("Estiem bot запущен!")
    app.run_polling()

if __name__=="__main__":
    main()
