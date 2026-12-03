from fastapi import FastAPI
from app.routers import quiz, summarise, chat

app = FastAPI(title="AI Learning Backend Mini Project")

app.include_router(chat.router)
app.include_router(summarise.router)
app.include_router(quiz.router)

@app.get("/health")
def health():
    return {"status": "ok"}