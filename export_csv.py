
import json
import csv

# Читаем журнал событий
with open("events_log.json", "r", encoding="utf-8") as file:
    events = json.load(file)

# Создаём CSV-файл
with open("events_log.csv", "w", encoding="utf-8-sig", newline="") as file:
    writer = csv.writer(file, delimiter=";")

    writer.writerow(["case_id", "timestamp", "activity", "category", "action"])

    for event in events:
        writer.writerow([
            event.get("case_id", ""),
            event.get("timestamp", ""),
            event.get("activity", ""),
            event.get("category", ""),
            event.get("action", "")
        ])

print("✅ CSV-журнал успешно создан!")
