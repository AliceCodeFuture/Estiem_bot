from ai_helper import classify_message

messages=[
    "Как вступить в ESTIEM?",
    "Хочу записаться на квиз",
    "Мне не понравилось мероприятие",
    "Какая завтра погода?"
]

for message in messages:
    category=classify_message(message)

    print("Сообщение:",message)
    print("Категория",category)
    print("-------------")