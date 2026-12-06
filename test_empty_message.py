
import asyncio
from unittest.mock import AsyncMock, MagicMock

from main import handle_message


async def test_empty_message():
    update = MagicMock()
    update.effective_message.text = ""
    update.effective_message.reply_text = AsyncMock()

    context = MagicMock()

    await handle_message(update, context)

    print("✅ Пустое сообщение обработано без ошибки!")


asyncio.run(test_empty_message())
