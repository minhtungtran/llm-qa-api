"""
api.py - FastAPI server cho hệ thống Q&A

Tạo 2 endpoints:
- POST /ask    → gửi câu hỏi, nhận câu trả lời
- GET  /health → kiểm tra server còn sống không
"""

from fastapi import FastAPI
from pydantic import BaseModel
from src.retriever import search
import time

# Khởi tạo FastAPI app
app = FastAPI(
    title="LLM Q&A API",
    description="Hệ thống hỏi đáp tài liệu tài chính sử dụng RAG",
    version="1.0.0"
)


# === Schema: định nghĩa cấu trúc dữ liệu request/response ===

class QuestionRequest(BaseModel):
    """Cấu trúc câu hỏi gửi lên"""
    question: str           # câu hỏi
    top_k: int = 3          # số kết quả muốn lấy (mặc định 3)


class AnswerResponse(BaseModel):
    """Cấu trúc câu trả lời trả về"""
    question: str           # câu hỏi gốc
    contexts: list          # các đoạn tài liệu liên quan
    answer: str             # câu trả lời tổng hợp
    latency_ms: float       # thời gian xử lý (milliseconds)


# === Endpoints ===

@app.get("/health")
def health_check():
    """Kiểm tra server hoạt động bình thường"""
    return {"status": "ok"}


@app.post("/ask", response_model=AnswerResponse)
def ask_question(req: QuestionRequest):
    """
    Nhận câu hỏi → Tìm tài liệu liên quan → Trả lời

    Hiện tại chưa có LLM generate câu trả lời,
    nên trả về context tìm được (sẽ thêm LLM sau).
    """
    start = time.time()

    # Tìm kiếm tài liệu liên quan
    results = search(req.question, top_k=req.top_k)

    # Tổng hợp context thành câu trả lời tạm
    # (Sau này sẽ thay bằng LLM generate)
    if results:
        answer = f"Dựa trên tài liệu, thông tin liên quan nhất: {results[0]['text']}"
    else:
        answer = "Không tìm thấy thông tin liên quan."

    latency = (time.time() - start) * 1000  # đổi sang ms

    return AnswerResponse(
        question=req.question,
        contexts=results,
        answer=answer,
        latency_ms=round(latency, 2)
    )