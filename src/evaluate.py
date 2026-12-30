"""
evaluate.py - Đánh giá chất lượng retrieval

Tạo bộ test cases (câu hỏi + đáp án mong đợi),
chạy qua retriever và đo:
- Hit Rate: có tìm được đoạn liên quan không
- MRR (Mean Reciprocal Rank): đoạn đúng nằm ở vị trí nào
- Average Score: điểm tương đồng trung bình
"""

from src.retriever import search
import json
from datetime import datetime

# Bộ test cases: câu hỏi + từ khóa mong đợi trong kết quả
TEST_CASES = [
    {
        "question": "Lãi suất tiết kiệm là bao nhiêu?",
        "expected_keywords": ["lãi suất", "tiết kiệm", "ngân hàng"]
    },
    {
        "question": "Chứng khoán hôm nay thế nào?",
        "expected_keywords": ["chứng khoán", "cổ phiếu", "VN-Index"]
    },
    {
        "question": "VNPAY là gì?",
        "expected_keywords": ["VNPAY", "thanh toán", "điện tử"]
    },
    {
        "question": "Blockchain hoạt động như thế nào?",
        "expected_keywords": ["blockchain", "phi tập trung", "giao dịch"]
    },
    {
        "question": "ETF là gì?",
        "expected_keywords": ["ETF", "quỹ", "chứng khoán"]
    },
]


def check_hit(result_text: str, keywords: list[str]) -> bool:
    """Kiểm tra kết quả có chứa ít nhất 1 keyword không"""
    text_lower = result_text.lower()
    return any(kw.lower() in text_lower for kw in keywords)


def evaluate():
    """Chạy evaluation trên toàn bộ test cases"""
    print(f"\n=== Evaluation: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} ===\n")

    total_hit = 0
    total_mrr = 0
    total_score = 0
    results_log = []

    for i, test in enumerate(TEST_CASES):
        question = test["question"]
        keywords = test["expected_keywords"]

        # Tìm kiếm
        results = search(question, top_k=3)

        # Tính Hit Rate
        hit = False
        mrr = 0
        top_score = 0

        for rank, r in enumerate(results):
            if check_hit(r["text"], keywords):
                if not hit:
                    hit = True
                    mrr = 1 / (rank + 1)  # MRR: 1/vị_trí
            if rank == 0:
                top_score = r["score"]

        total_hit += int(hit)
        total_mrr += mrr
        total_score += top_score

        status = "HIT" if hit else "MISS"
        print(f"  [{status}] Q{i+1}: {question}")
        print(f"         Top score: {top_score:.4f} | MRR: {mrr:.2f}")

        results_log.append({
            "question": question,
            "hit": hit,
            "mrr": mrr,
            "top_score": round(top_score, 4)
        })

    # Tổng kết
    n = len(TEST_CASES)
    print(f"\n--- Kết quả ---")
    print(f"Hit Rate:    {total_hit}/{n} ({total_hit/n*100:.0f}%)")
    print(f"MRR:         {total_mrr/n:.4f}")
    print(f"Avg Score:   {total_score/n:.4f}")

    # Lưu kết quả
    report = {
        "timestamp": datetime.now().isoformat(),
        "hit_rate": round(total_hit / n, 4),
        "mrr": round(total_mrr / n, 4),
        "avg_score": round(total_score / n, 4),
        "details": results_log
    }

    with open("logs/eval_results.json", "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print(f"\nĐã lưu kết quả vào logs/eval_results.json")


if __name__ == "__main__":
    evaluate()