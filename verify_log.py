import json
import hashlib

with open("events_log.json","r",encoding="utf-8") as file:
    events=json.load(file)

previous_hash="0"*64

for event in events:
    if event["prev_hash"]!=previous_hash:
        print("Ошибка! Нарушена связь между записями.")
        break
    saved_hash=event["hash"]

    data=event.copy()
    del data["hash"]

    text=json.dumps(data,ensure_ascii=False,sort_keys=True)
    new_hash= hashlib.sha256(text.encode("utf-8")).hexdigest()

    if new_hash!=saved_hash:
        print("Ошибка! Данные журнала были изменены.")
        break
    previous_hash=saved_hash
else:
    print("Журнал не изменен. Хэш-цепочка корректна.")
