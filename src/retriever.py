"""
retriever.py - Tìm kiếm tài liệu liên quan từ Qdrant

Flow: Câu hỏi → Embedding → Tìm vectors gần nhất → Trả về text
"""

from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient


# Load model và kết nối Qdrant (1 lần duy nhất)
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
client = QdrantClient(path="./qdrant_db")


def search(query: str, top_k: int = 3):
    """
    Tìm top_k chunks liên quan nhất với câu hỏi.

    Cách hoạt động:
    1. Biến câu hỏi thành vector (giống lúc ingest)
    2. So sánh vector câu hỏi với tất cả vectors trong Qdrant
    3. Trả về top_k kết quả gần nhất (cosine similarity cao nhất)
    """
    # Biến câu hỏi thành vector
    query_vector = model.encode(query).tolist()

    # Tìm kiếm trong Qdrant
    results = client.query_points(
        collection_name="documents",
        query=query_vector,
        limit=top_k,
    )

    # Trích xuất text từ kết quả
    contexts = []
    for point in results.points:
        contexts.append({
            "text": point.payload["text"],
            "score": point.score,  # điểm similarity (0-1, càng cao càng liên quan)
        })

    return contexts


# Test thử
if __name__ == "__main__":
    query = "Lãi suất tiết kiệm là bao nhiêu?"
    print(f"Câu hỏi: {query}\n")

    results = search(query)
    for i, r in enumerate(results):
        print(f"Kết quả {i+1} (score: {r['score']:.4f}):")
        print(f"  {r['text'][:200]}")
        print()