import os
import json
import asyncio
import logging
import uuid
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from telegram import ReplyKeyboardMarkup
from telegram.ext import MessageHandler, filters
from ai_helper import find_questions_with_ai, classify_message
from registration import registration_handler
from appeals import save_appeal, get_pending_appeals,close_appeal
from event_logger import log_event,generate_report


load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")


def load_knowledge_base():
    with open("knowledge_base.json", "r", encoding="utf-8") as file:
        return json.load(file)


def find_answer(question):
    knowledge_base = load_knowledge_base()

    for item in knowledge_base:
        if question.lower().strip() == item["question"].lower().strip():
            return item["answer"]
    return None


def load_events():
    with open("events.json", "r", encoding="utf-8") as file:
        return json.load(file)


def get_events_text():
    events = load_events()

    if not events:
        return "📅 Пока мероприятий нет"
    result = "📅 Ближайшие мероприятия ESTIEM:\n\n"

    for event in events:
        result += (
            f"🎯 {event['title']}\n"
            f"📆 Дата: {event['date']}\n"
            f"🕒 Время: {event['time']}\n"
            f"📍 Место: {event['place']}\n"
            f"📝 {event['description']}\n\n"
        )
    result += "Для участия нажми кнопку «Записаться» в меню."
    return result


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        ["📖 Об ESTIEM", "📅 Мероприятия"],
        ["🎟 Записаться", "✉️ Связь с организатором"]
    ]
    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True
    )
    await update.message.reply_text("Привет! 👋 Добро пожаловать в Estiem!\n"
                                    "Я Estiem bot - твой помошник со студенческими мероприятиями.\n"
                                    "Помогу узнать о мероприятиях ESTIEM "
                                    "и записаться на участие!\n\n"
                                    "Выбери нужный раздел:",
                                    reply_markup=reply_markup)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message

    if message is None or message.text is None:
        return
    text = message.text.strip()
    if not text:
        await message.reply_text(
            "⚠️ Сообщение пустое. Напиши свой вопрос об ESTIEM."
        )
        return
    case_id = f"case_{uuid.uuid4().hex[:12]}"
    log_event("other", "received", case_id, "message_received")
    if text == "📖 Об ESTIEM":
        answer = (
            "ESTIEM — европейская студенческая организация, "
            "объединяющая студентов, интересующихся инженерией "
            "и менеджментом.Участники ESTIEM могут посещать мероприятия, участвовать в студенческих проектах и многое другое."
        )
    elif text == "📅 Мероприятия":
        answer = get_events_text()

    elif text == "🎟 Записаться":
        answer = (
            "🎟 Здесь ты сможешь записаться "
            "на интересующее мероприятие.\n"
            "Функция регистрации пока разрабатывается."
        )
    elif text == "✉️ Связь с организатором":
        answer = (
            "✉️ Здесь можно будет оставить обращение "
            "для организатора ESTIEM."
        )

    else:
        if any(word in text.lower() for word in [
            "сотрудничество",
            "сотрудничать",
            "предложить проект",
            "предложить мероприятие"
        ]):
            category = "cooperation"

        elif any(word in text.lower() for word in [
            "записаться",
            "зарегистрироваться",
            "хочу на квиз"
        ]):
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

                log_event(
                    "system",
                    "ai_unavailable",
                    case_id,
                    "classification_failed"
                )

                answer = find_answer(text)

                if answer is None:
                    answer = (
                        "⚠️ Нейросеть временно недоступна.\n"
                        "Не удалось определить категорию вопроса.\n"
                        "Попробуй позже или обратись к организатору."
                    )

                await message.reply_text(answer)
                return

        log_event(category, "classified", case_id, "classification")

        if category == "cooperation":
            try:
                appeal_id = save_appeal(
                    "cooperation",
                    "Предложение сотрудничества или проекта"
                )
                log_event("request", "escalated", case_id, "appeal_created")

                answer = (
                    f"✅ Предложение №{appeal_id} зарегистрировано!\n"
                    "Оно ожидает рассмотрения организатором ESTIEM."
                )
            except Exception as error:
                print("Ошибка сохранения:", repr(error))
                answer = "Не удалось сохранить предложение."
        elif category == "question":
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

                    log_event(
                        "system",
                        "ai_unavailable",
                        case_id,
                        "knowledge_search_failed"
                    )

                    answer = None

            if answer is None:
                try:
                    appeal_id = save_appeal(
                        "unknown_question",
                        "Вопрос отсутствует в базе знаний"
                    )
                    log_event("question", "escalated", case_id, "appeal_created")

                    answer = (
                        f"❓ Я не нашёл ответа на этот вопрос.\n"
                        f"✅ Обращение №{appeal_id} сохранено "
                        "для рассмотрения организатором."
                    )

                except Exception as error:
                    print("Ошибка сохранения обращения:", repr(error))
                    answer = (
                        "Не удалось найти ответ и сохранить обращение. "
                        "Попробуй позже."
                    )
            else:
                log_event("question", "answered",case_id, "knowledge_base_search")

        elif category == "request":
            answer = (
                "🎟 Хочешь записаться на мероприятие?\n\n"
                "Нажми кнопку «🎟 Записаться» в меню бота.\n"
                "Я покажу доступные мероприятия и помогу "
                "оформить регистрацию."
            )

        elif category == "complaint":
            try:
                appeal_id = save_appeal(
                    "complaint",
                    "Жалоба на организацию мероприятия"
                )
                log_event("complaint", "escalated", case_id, "appeal_created")
                answer = (
                    f"✅ Жалоба №{appeal_id} зарегистрирована!\n"
                    "Обращение ожидает рассмотрения организатором."
                )
            except Exception as error:
                print("Ошибка сохранения жалобы:", repr(error))
                answer = (
                    "⚠️ Не удалось сохранить жалобу. "
                    "Попробуй позже."
                )
        else:
            log_event("other", "rejected", case_id, "message_rejected")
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


async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        f"Твой Telegram ID: {update.effective_user.id}"
    )


async def show_appeals(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = os.getenv("ADMIN_ID")

    if not admin_id:
        await update.effective_message.reply_text(
            "Администратор не настроен."
        )
        return
    if str(update.effective_user.id) != admin_id:
        await update.effective_message.reply_text(
            "⛔ У тебя нет доступа к этой команде."
        )
        return
    try:
        appeals=get_pending_appeals()
    except Exception as error:
        print("Ошибка чтения обращений:",repr(error))
        await update.effective_message.reply_text(
            "Не удалось загрузить обращения."
        )
        return
    if not appeals:
        await update.effective_message.reply_text(
            "✅ Нет обращений, ожидающих рассмотрения."
        )
        return

    result = "📋 Обращения для организатора:\n\n"

    for appeal in appeals:
        result += (
            f"🔹 Обращение №{appeal['id']}\n"
            f"Категория: {appeal['category']}\n"
            f"Причина: {appeal['reason']}\n"
            f"Дата: {appeal['timestamp']}\n\n"
        )

    await update.effective_message.reply_text(result)


async def close_appeal_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = os.getenv("ADMIN_ID")

    if not admin_id or str(update.effective_user.id) != admin_id:
        await update.effective_message.reply_text(
            "⛔ У тебя нет доступа к этой команде."
        )
        return

    if len(context.args) != 1 or not context.args[0].isdigit():
        await update.effective_message.reply_text(
            "Укажи номер обращения. Например: /close 2"
        )
        return

    appeal_id = int(context.args[0])

    try:
        result = close_appeal(appeal_id)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print("Ошибка закрытия обращения:", repr(error))
        await update.effective_message.reply_text(
            "Не удалось обновить обращение."
        )
        return

    if result == "success":
        answer = f"✅ Обращение №{appeal_id} отмечено рассмотренным."
    elif result == "already_closed":
        answer = f"Обращение №{appeal_id} уже рассмотрено."
    else:
        answer = f"Обращение №{appeal_id} не найдено."

    await update.effective_message.reply_text(answer)


async def report_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = os.getenv("ADMIN_ID")

    if not admin_id or str(update.effective_user.id) != admin_id:
        await update.effective_message.reply_text(
            "⛔ У тебя нет доступа к отчёту."
        )
        return

    try:
        report = generate_report()

    except Exception as error:
        print("Ошибка создания отчёта:", repr(error))
        await update.effective_message.reply_text(
            "Не удалось сформировать отчёт."
        )
        return

    await update.effective_message.reply_text(report)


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
    app.add_handler(CommandHandler("start", start))
    app.add_handler(registration_handler)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.add_handler(CommandHandler("myid", my_id))
    app.add_handler(CommandHandler("appeals", show_appeals))
    app.add_handler(CommandHandler("close", close_appeal_command))
    app.add_handler(CommandHandler("report", report_command))
    app.add_error_handler(error_handler)
    print("Estiem bot запущен!")
    app.run_polling()


if __name__ == "__main__":
    main()
