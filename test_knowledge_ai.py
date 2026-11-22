import json

from ai_helper import find_questions_with_ai

with open("knowledge_base.json","r",encoding="utf-8") as file:
    knowledge_base=json.load(file)

question="Привет, я хочу вступить в вашу организацию!"

answer=find_questions_with_ai(
    question,
    knowledge_base
)

print("Вопрос: ",question)
print("Ответ: ", answer)