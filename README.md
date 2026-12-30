# LLM Q&A API

Hệ thống hỏi đáp tài liệu tài chính sử dụng RAG (Retrieval-Augmented Generation).

## Tính năng

- **RAG Pipeline**: Load tài liệu → Chunking → Embedding → Vector search (Qdrant)
- **Auto Crawler**: Tự động crawl tin tài chính từ VnExpress, VnEconomy qua RSS
- **Scheduled Pipeline**: APScheduler tự động crawl + ingest mỗi 60 phút
- **REST API**: FastAPI với Swagger UI tự động
- **Monitoring**: Ghi log request, thống kê latency, score quality

## Tech Stack

- Python 3.13
- FastAPI + Uvicorn
- Sentence-Transformers (all-MiniLM-L6-v2)
- Qdrant (vector database, local mode)
- LangChain (document loading, text splitting)
- APScheduler (task scheduling)

## Cấu trúc project

```
llm-qa-api/
├── data/                  # Tài liệu (crawl tự động + thủ công)
├── logs/                  # API logs (JSONL)
├── src/
│   ├── api.py             # FastAPI server (endpoints)
│   ├── ingest.py          # RAG ingest pipeline
│   ├── retriever.py       # Similarity search
│   ├── crawler.py         # Auto crawl tin tài chính
│   ├── scheduler.py       # Scheduled crawl + ingest
│   └── logger.py          # Monitoring & logging
├── requirements.txt
└── README.md
```

## Cài đặt

```bash
git clone https://github.com/minhtungtran/llm-qa-api.git
cd llm-qa-api
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

## Sử dụng

```bash
# 1. Crawl data
python src/crawler.py

# 2. Ingest vào vector DB
python src/ingest.py

# 3. Chạy API server
python -m uvicorn src.api:app --reload
```

Truy cập Swagger UI: http://127.0.0.1:8000/docs

## API Endpoints

| Method | Endpoint | Mô tả                                   |
| ------ | -------- | --------------------------------------- |
| GET    | /health  | Health check                            |
| POST   | /ask     | Gửi câu hỏi, nhận câu trả lời + context |
| GET    | /stats   | Xem thống kê monitoring                 |

## Ví dụ

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "Chứng khoán hôm nay thế nào?"}'
```
