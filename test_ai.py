import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key=os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Не найден GEMINI_API_KEY в .env")

client=genai.Client(api_key=api_key)

response=client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents="Привет! Ответь одним предложением: что такое студенческий клуб?"
)
print(response.text)