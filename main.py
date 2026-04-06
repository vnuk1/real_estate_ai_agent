from fastapi import FastAPI
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv
import os

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

app = FastAPI()

model = ChatOpenAI(
    openai_api_key=OPENROUTER_API_KEY,
    base_url="https://openrouter.ai/api/v1",
    model="stepfun/step-3.5-flash:free",
    temperature=0.7
)

# Хранилище саммари (смысла) для каждого пользователя
sessions_summary = {}

class ChatRequest(BaseModel):
    user_id: str
    user_message: str

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    uid = request.user_id
    msg = request.user_message
    
    # Достаем старое саммари (смысл прошлых встреч)
    current_summary = sessions_summary.get(uid, "Это начало общения.")

    system_prompt = f"""Ты профессиональный консультант по недвижимости. 
    Суть предыдущих бесед: {current_summary}

    Правила:
    - Выясняй бюджет, локацию, тип недвижимости
    - Предупреждай о рисках
    - Не давай юридических гарантий
    - Задавай 1-2 уточняющих вопроса за раз
    """
    # 2. Основной запрос к ИИ с учетом накопленного смысла
    prompt = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=msg)
    ]

    try:
        # Отвечаем пользователю
        response = model.invoke(prompt)
        ai_text = response.content

        # 3. Обновляем смысл (Саммари) в фоне
        # Просим Qwen сжать диалог в одно предложение для памяти
        summary_update_text = (
            f"Текущее саммари: {current_summary}\n"
            f"Новое от юзера: {msg}\n"
            f"Твой ответ: {ai_text}\n"
            f"Сформулируй ОДНИМ предложением новый общий смысл беседы."
        )
        new_summary = model.invoke([HumanMessage(content=summary_update_text)])
        sessions_summary[uid] = new_summary.content

        return {
            "user_id": uid, 
            "response": ai_text,
            "memory_state": sessions_summary[uid] # Видим, что он запомнил
        }

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)