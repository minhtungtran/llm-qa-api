"""
crawler.py - Tự động crawl tin tài chính từ web

Lấy tin từ RSS feed của các trang tài chính Việt Nam,
lưu vào folder data/ để ingest vào hệ thống RAG.
"""

import requests
import xml.etree.ElementTree as ET
import os
from datetime import datetime

# Danh sách RSS feeds tài chính
RSS_FEEDS = [
    {
        "name": "vnexpress_kinh_doanh",
        "url": "https://vnexpress.net/rss/kinh-doanh.rss"
    },
    {
        "name": "vneconomy_taichinh",
        "url": "https://vneconomy.vn/tai-chinh.rss"
    },
]


def crawl_rss(feed_url: str) -> list[str]:
    """
    Đọc RSS feed, trả về danh sách tiêu đề + mô tả bài viết.
    """
    try:
        response = requests.get(feed_url, timeout=10)
        response.raise_for_status()

        root = ET.fromstring(response.content)
        articles = []

        for item in root.findall(".//item"):
            title = item.findtext("title", "")
            description = item.findtext("description", "")

            # Loại bỏ HTML tags đơn giản
            import re
            description = re.sub(r"<[^>]+>", "", description)

            if title and description:
                articles.append(f"{title}. {description}")

        return articles

    except Exception as e:
        print(f"Lỗi crawl {feed_url}: {e}")
        return []


def save_articles(articles: list[str], filename: str):
    """Lưu danh sách bài viết vào file trong data/"""
    if not articles:
        print(f"Không có bài viết nào cho {filename}")
        return

    filepath = os.path.join("data", filename)
    with open(filepath, "w", encoding="utf-8") as f:
        for article in articles:
            f.write(article.strip() + "\n")

    print(f"Đã lưu {len(articles)} bài vào {filepath}")


def crawl_all():
    """Crawl tất cả RSS feeds và lưu vào data/"""
    print(f"\n--- Bắt đầu crawl: {datetime.now()} ---")

    for feed in RSS_FEEDS:
        print(f"Đang crawl: {feed['name']}...")
        articles = crawl_rss(feed["url"])
        save_articles(articles, f"{feed['name']}.txt")

    print(f"--- Crawl xong: {datetime.now()} ---\n")


if __name__ == "__main__":
    crawl_all()