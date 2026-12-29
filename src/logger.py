"""
logger.py - Ghi log mọi request đến API

Theo dõi: câu hỏi, thời gian xử lý, số kết quả, score
→ Phát hiện khi model chạy chậm hoặc trả kết quả kém
"""

import json
import os
from datetime import datetime


LOG_FILE = "logs/api_logs.jsonl"


def ensure_log_dir():
    os.makedirs("logs", exist_ok=True)


def log_request(question: str, contexts: list, latency_ms: float):
    """Ghi 1 dòng log cho mỗi request"""
    ensure_log_dir()

    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "question": question,
        "num_results": len(contexts),
        "top_score": contexts[0]["score"] if contexts else 0,
        "latency_ms": round(latency_ms, 2),
    }

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")


def get_stats():
    """Tính thống kê từ logs"""
    ensure_log_dir()

    if not os.path.exists(LOG_FILE):
        return {"total_requests": 0, "message": "Chưa có log nào"}

    logs = []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                logs.append(json.loads(line))

    if not logs:
        return {"total_requests": 0}

    latencies = [l["latency_ms"] for l in logs]
    scores = [l["top_score"] for l in logs if l["top_score"] > 0]

    return {
        "total_requests": len(logs),
        "avg_latency_ms": round(sum(latencies) / len(latencies), 2),
        "max_latency_ms": round(max(latencies), 2),
        "min_latency_ms": round(min(latencies), 2),
        "avg_top_score": round(sum(scores) / len(scores), 4) if scores else 0,
        "low_score_requests": sum(1 for s in scores if s < 0.3),
    }