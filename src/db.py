"""
db.py - SQLite database cho logging và monitoring

Thay JSONL bằng SQLite để demo khả năng SQL.
"""

import sqlite3
import os
from datetime import datetime

DB_PATH = "logs/api_logs.db"


def get_connection():
    os.makedirs("logs", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS request_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            question TEXT NOT NULL,
            num_results INTEGER,
            top_score REAL,
            latency_ms REAL
        )
    """)
    conn.commit()
    return conn


def log_to_db(question: str, results: list, latency_ms: float):
    """Ghi log request vào SQLite"""
    conn = get_connection()
    top_score = results[0]["score"] if results else 0
    conn.execute(
        "INSERT INTO request_logs (timestamp, question, num_results, top_score, latency_ms) VALUES (?, ?, ?, ?, ?)",
        (datetime.now().isoformat(), question, len(results), round(top_score, 4), round(latency_ms, 2))
    )
    conn.commit()
    conn.close()


def get_stats_from_db() -> dict:
    """Lấy thống kê từ SQLite"""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM request_logs")
    total = cur.fetchone()[0]

    if total == 0:
        conn.close()
        return {"total_requests": 0, "message": "Chưa có request nào"}

    cur.execute("""
        SELECT 
            COUNT(*) as total,
            ROUND(AVG(latency_ms), 2) as avg_latency,
            ROUND(MAX(latency_ms), 2) as max_latency,
            ROUND(MIN(latency_ms), 2) as min_latency,
            ROUND(AVG(top_score), 4) as avg_score,
            SUM(CASE WHEN top_score < 0.3 THEN 1 ELSE 0 END) as low_score
        FROM request_logs
    """)
    row = cur.fetchone()
    conn.close()

    return {
        "total_requests": row[0],
        "avg_latency_ms": row[1],
        "max_latency_ms": row[2],
        "min_latency_ms": row[3],
        "avg_top_score": row[4],
        "low_score_requests": row[5]
    }