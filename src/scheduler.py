"""
scheduler.py - Tự động chạy ingest data định kỳ

Thay vì dùng Airflow (cần Linux/Docker), dùng APScheduler
để demo khả năng automated pipeline.
Trong production thật sẽ dùng Airflow/Prefect.
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from src.ingest import ingest_documents
from datetime import datetime


def scheduled_ingest():
    """Job chạy định kỳ: crawl tin mới rồi re-ingest"""
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    print(f"\n[{timestamp}] Bắt đầu crawl + ingest...")
    try:
        from src.crawler import crawl_all
        crawl_all()
        ingest_documents()
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Crawl + ingest thành công!")
    except Exception as e:
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Lỗi: {e}")


def start_scheduler(interval_minutes: int = 60):
    """
    Khởi động scheduler chạy nền.
    
    interval_minutes: bao nhiêu phút chạy 1 lần (mặc định 60 phút)
    """
    scheduler = BackgroundScheduler()
    scheduler.add_job(
        scheduled_ingest,
        trigger=IntervalTrigger(minutes=interval_minutes),
        id="ingest_job",
        name="Auto ingest documents",
        replace_existing=True,
    )
    scheduler.start()
    print(f"Scheduler đã bật - ingest mỗi {interval_minutes} phút")
    return scheduler


if __name__ == "__main__":
    # Test: chạy mỗi 1 phút để xem
    scheduler = start_scheduler(interval_minutes=1)
    
    print("Scheduler đang chạy. Nhấn Ctrl+C để dừng.")
    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        scheduler.shutdown()
        print("Đã dừng scheduler.")