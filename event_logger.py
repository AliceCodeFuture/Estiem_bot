import json
import hashlib
from datetime import datetime
from pathlib import Path

LOG_FILE=Path(__file__).resolve().parent / "events_log.json"


def log_event(category, action, case_id=None, activity=None):
    with open(LOG_FILE, "r", encoding="utf-8") as file:
        events = json.load(file)

    if case_id is None:
        case_id = f"case_{len(events) + 1}"

    if activity is None:
        activity = action

    if events:
        prev_hash=events[-1]["hash"]
    else:
        prev_hash="0"*64

    event = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "case_id": case_id,
        "category": category,
        "activity": activity,
        "action": action,
        "prev_hash":prev_hash
    }
    text=json.dumps(event,ensure_ascii=False,sort_keys=True)
    event["hash"]=hashlib.sha256(text.encode("utf-8")).hexdigest()

    events.append(event)

    with open(LOG_FILE, "w", encoding="utf-8") as file:
        json.dump(events, file, ensure_ascii=False, indent=4)




def generate_report():
    with open(LOG_FILE, "r", encoding="utf-8") as file:
        events = json.load(file)

    total = len(events)

    categories = {}
    escalated = 0

    for event in events:
        category = event["category"]
        categories[category] = categories.get(category, 0) + 1

        if event["action"] == "escalated":
            escalated += 1

    report = f"📊 Отчёт Estiem bot\n\nВсего событий: {total}\n\n"

    report += "Категории обращений:\n"

    for category, count in categories.items():
        report += f"• {category}: {count}\n"

    report += f"\nПередано организатору: {escalated}"

    return report
