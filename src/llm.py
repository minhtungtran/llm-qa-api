"""
llm.py - Gọi LLM để generate câu trả lời từ context

Dùng Google Gemini (miễn phí) để tổng hợp thông tin
từ các đoạn tài liệu tìm được thành câu trả lời tự nhiên.
"""

import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model = genai.GenerativeModel("gemini-3.8-flash")

def generate_answer(question: str, contexts: list[dict]) -> str:
    """
    Nhận câu hỏi + context từ retriever,
    gọi Gemini generate câu trả lời.
    """
    if not contexts:
        return "Không tìm thấy thông tin liên quan."

    # Ghép context thành 1 đoạn
    context_text = "\n".join([c["text"] for c in contexts])

    prompt = f"""Dựa trên thông tin sau đây, hãy trả lời câu hỏi bằng tiếng Việt.
Chỉ trả lời dựa trên thông tin được cung cấp, không bịa thêm.

Thông tin:
{context_text}

Câu hỏi: {question}

Trả lời:"""

    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"Lỗi khi gọi LLM: {e}"