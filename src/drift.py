"""
drift.py - Phát hiện data drift

So sánh phân phối embedding của data cũ vs data mới
để phát hiện khi dữ liệu thay đổi đáng kể.
Nếu drift lớn → cần re-ingest hoặc retrain.
"""

import numpy as np
from scipy.spatial.distance import cosine
from src.retriever import client, model
from datetime import datetime
import json
import os


def get_all_embeddings():
    """Lấy tất cả embeddings hiện có trong Qdrant"""
    results = client.scroll(
        collection_name="documents",
        limit=1000,
        with_vectors=True
    )
    vectors = [point.vector for point in results[0]]
    return np.array(vectors)


def compute_centroid(vectors: np.ndarray) -> np.ndarray:
    """Tính vector trung tâm (centroid) của tập embeddings"""
    return vectors.mean(axis=0)


def detect_drift(new_texts: list[str], threshold: float = 0.1) -> dict:
    """
    So sánh embeddings mới với embeddings cũ trong DB.
    
    - Tính centroid cũ (từ Qdrant)
    - Tính centroid mới (từ texts mới)
    - Đo cosine distance giữa 2 centroid
    - Nếu distance > threshold → có drift
    """
    # Centroid cũ
    old_vectors = get_all_embeddings()
    if len(old_vectors) == 0:
        return {"drift": False, "message": "Chưa có data cũ"}

    old_centroid = compute_centroid(old_vectors)

    # Centroid mới
    new_vectors = model.encode(new_texts)
    new_centroid = compute_centroid(np.array(new_vectors))

    # Cosine distance
    distance = cosine(old_centroid, new_centroid)
    has_drift = distance > threshold

    result = {
        "timestamp": datetime.now().isoformat(),
        "old_count": len(old_vectors),
        "new_count": len(new_texts),
        "cosine_distance": round(float(distance), 6),
        "threshold": threshold,
        "drift_detected": bool(has_drift)    }

    # Lưu log
    os.makedirs("logs", exist_ok=True)
    with open("logs/drift_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")

    return result


if __name__ == "__main__":
    # Test: so sánh data hiện tại với vài câu mới
    test_texts = [
        "Bitcoin tăng mạnh trong tuần qua, vượt mốc 100,000 USD",
        "Ngân hàng Nhà nước giảm lãi suất điều hành",
        "Thị trường bất động sản phục hồi sau đại dịch"
    ]

    print("Đang phân tích drift...")
    result = detect_drift(test_texts)

    print(f"\nKết quả:")
    print(f"  Data cũ: {result['old_count']} vectors")
    print(f"  Data mới: {result['new_count']} texts")
    print(f"  Cosine distance: {result['cosine_distance']}")
    print(f"  Threshold: {result['threshold']}")
    print(f"  Drift detected: {'CÓ' if result['drift_detected'] else 'KHÔNG'}")