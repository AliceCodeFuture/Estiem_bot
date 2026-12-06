from ai_helper import classify_message

messages=[
    "Как вступить в ESTIEM?",
    "Хочу записаться на квиз",
    "Мне не понравилось мероприятие",
    "Какая завтра погода?"
]

for message in messages:
    try:
        category = classify_message(message)
        print("Категория:", category)
    except Exception as error:
        print("Ошибка Gemini:", error)
        break

    print("Сообщение:",message)
    print("-------------")