from event_logger import log_event

log_event("question", "answered")
log_event("complaint", "escalated")
log_event("other", "rejected")

print("Тестовые события записаны!")

log_event(
    "question",
    "answered",
    case_id="test_case_001",
    activity="knowledge_base_search"
)

print("Событие с case_id записано!")
