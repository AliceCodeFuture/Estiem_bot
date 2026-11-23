import json
import re

from pathlib import Path

from telegram import Update
from telegram.ext import (
    ConversationHandler,
    MessageHandler,
    CommandHandler,
    ContextTypes,
    filters,
)

EVENT, FULL_NAME, GROUP, USERNAME = range(4)

BASE_DIR = Path(__file__).resolve().parent
EVENTS_FILE = BASE_DIR / "events.json"
REGISTRATIONS_FILE = BASE_DIR / "registrations.json"


def load_events():
    with open(EVENTS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_registration(data):
    with open(REGISTRATIONS_FILE, "r", encoding="utf-8") as file:
        registrations = json.load(file)

    next_id = max(
        (item["id"] for item in registrations),
        default=0
    ) + 1

    data["id"] = next_id
    data["status"] = "registered"

    registrations.append(data)

    with open(REGISTRATIONS_FILE, "w", encoding="utf-8") as file:
        json.dump(
            registrations,
            file,
            ensure_ascii=False,
            indent=4
        )

    return next_id


async def start_registration(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    events = [
        event for event in load_events()
        if event.get("registration_open", False)
    ]

    if not events:
        await update.effective_message.reply_text(
            "Сейчас нет мероприятий с открытой регистрацией."
        )
        return ConversationHandler.END

    context.user_data["registration"] = {}

    text = "🎟 Выбери мероприятие, введя его номер:\n\n"

    for event in events:
        text += (
            f"{event['id']}. {event['title']}\n"
            f"Дата: {event['date']}\n\n"
        )

    text += "Для отмены введи /cancel."

    await update.effective_message.reply_text(text)

    return EVENT


async def choose_event(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    text = update.effective_message.text.strip()

    events = [
        event for event in load_events()
        if event.get("registration_open", False)
    ]

    event = next(
        (item for item in events if str(item["id"]) == text),
        None
    )

    if event is None:
        await update.effective_message.reply_text(
            "Неверный номер. Выбери мероприятие из списка."
        )
        return EVENT

    context.user_data["registration"]["event_id"] = event["id"]

    await update.effective_message.reply_text(
        "Введи вымышленное ФИО участника:"
    )

    return FULL_NAME


async def get_full_name(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    full_name = update.effective_message.text.strip()

    if len(full_name.split()) != 3:
        await update.effective_message.reply_text(
            "Введи три слова: фамилию, имя и отчество."
        )
        return FULL_NAME

    context.user_data["registration"]["full_name"] = full_name

    await update.effective_message.reply_text(
        "Введи учебную группу, например ИБ-01:"
    )

    return GROUP


async def get_group(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    group = update.effective_message.text.strip()

    if not 2 <= len(group) <= 30:
        await update.effective_message.reply_text(
            "Укажи группу длиной от 2 до 30 символов."
        )
        return GROUP

    context.user_data["registration"]["group"] = group

    await update.effective_message.reply_text(
        "Введи вымышленный Telegram-ник, например @ivanov_test:"
    )

    return USERNAME


async def get_username(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    username = update.effective_message.text.strip()

    if not re.fullmatch(r"@[A-Za-z0-9_]{5,32}", username):
        await update.effective_message.reply_text(
            "Неверный формат ника. Пример: @ivanov_test"
        )
        return USERNAME

    data = context.user_data["registration"]

    data["telegram_username"] = username

    try:
        registration_id = save_registration(data.copy())
    except (OSError, ValueError, KeyError, TypeError) as error:
        print("Ошибка сохранения заявки:", repr(error))
        await update.effective_message.reply_text(
            "Не удалось сохранить заявку. Попробуй позже."
        )
        context.user_data.pop("registration", None)
        return ConversationHandler.END

    await update.effective_message.reply_text(
        f"✅ Заявка №{registration_id} сохранена!\n\n"
        f"ФИО: {data['full_name']}\n"
        f"Группа: {data['group']}\n"
        f"Telegram: {username}"
    )

    context.user_data.pop("registration", None)

    return ConversationHandler.END


async def cancel_registration(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    context.user_data.pop("registration", None)

    await update.effective_message.reply_text(
        "Регистрация отменена."
    )

    return ConversationHandler.END


registration_handler = ConversationHandler(
    entry_points=[
        MessageHandler(
            filters.Regex(r"^🎟 Записаться$"),
            start_registration
        )
    ],
    states={
        EVENT: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                choose_event
            )
        ],
        FULL_NAME: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                get_full_name
            )
        ],
        GROUP: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                get_group
            )
        ],
        USERNAME: [
            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                get_username
            )
        ],
    },
    fallbacks=[
        CommandHandler("cancel", cancel_registration)
    ],
)
