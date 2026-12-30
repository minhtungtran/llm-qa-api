"""
api.py - FastAPI server cho hệ thống Q&A

Tạo 3 endpoints:
- POST /ask    → gửi câu hỏi, nhận câu trả lời
- GET  /health → kiểm tra server còn sống không
- GET  /stats  → xem thống kê performance
"""

from fastapi import FastAPI
from pydantic import BaseModel
from src.retriever import search
from src.scheduler import start_scheduler
from src.logger import log_request, get_stats
from src.db import log_to_db, get_stats_from_db
import time

# Khởi tạo FastAPI app
app = FastAPI(
    title="LLM Q&A API",
    description="Hệ thống hỏi đáp tài liệu tài chính sử dụng RAG",
    version="1.0.0"
)

# Khởi động scheduler khi server chạy
scheduler = start_scheduler(interval_minutes=60)


class QuestionRequest(BaseModel):
    question: str
    top_k: int = 3


class AnswerResponse(BaseModel):
    question: str
    contexts: list
    answer: str
    latency_ms: float


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/ask", response_model=AnswerResponse)
def ask_question(req: QuestionRequest):
    start = time.time()

    results = search(req.question, top_k=req.top_k)

    from src.llm import generate_answer
    answer = generate_answer(req.question, results)

    latency = (time.time() - start) * 1000

    log_request(req.question, results, latency)
    log_to_db(req.question, results, latency)
    return AnswerResponse(
        question=req.question,
        contexts=results,
        answer=answer,
        latency_ms=round(latency, 2)
    )


@app.get("/stats")
def get_monitoring_stats():
    return get_stats_from_db()