from appeals import save_appeal

appeal_id = save_appeal(
    "complaint",
    "Жалоба на организацию мероприятия"
)

print("Создано обращение №", appeal_id)
