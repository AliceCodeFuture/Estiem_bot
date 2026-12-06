import json
from datetime import datetime
from pathlib import Path

BASE_DIR=Path(__file__).resolve().parent
APPEALS_FILE=BASE_DIR/"appeals.json"

def save_appeal(category,reason):
    with open(APPEALS_FILE,"r",encoding="utf-8") as file:
        appeals=json.load(file)

    next_id=max(
        (item["id"] for item in appeals),
        default=0
    )+1
    appeal={
        "id": next_id,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "category": category,
        "reason": reason,
        "status": "pending"
    }
    appeals.append(appeal)

    with open(APPEALS_FILE,"w",encoding="utf-8") as file:
        json.dump(appeals,file,ensure_ascii=False,indent=4)

    return next_id


def get_pending_appeals():
    with open(APPEALS_FILE, "r", encoding="utf-8") as file:
        appeals = json.load(file)

    return [
        appeal for appeal in appeals
        if appeal["status"] == "pending"
    ]

def close_appeal(appeal_id):
    with open(APPEALS_FILE,"r",encoding="utf-8") as file:
        appeals=json.load(file)

    for appeal in appeals:
        if appeal["id"]==appeal_id:
            if appeal["status"]=="resolved":
                return "already_closed"

            appeal["status"]="resolved"

            with open(APPEALS_FILE,"w",encoding="utf-8") as file:
                json.dump(
                    appeals,
                    file,
                    ensure_ascii=False,
                    indent=4
                )

            return "success"
    return "not_found"
