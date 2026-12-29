"""
ingest.py - Load tài liệu, tạo embeddings, lưu vào Qdrant

Flow: Đọc file text → Chia nhỏ (chunk) → Biến thành vector → Lưu vào database
"""

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct


def ingest_documents():
    # === BƯỚC 1: Load tài liệu từ folder data/ ===
    # DirectoryLoader đọc tất cả file .txt trong folder data/
    loader = DirectoryLoader("data/", glob="*.txt", loader_cls=TextLoader,
                             loader_kwargs={"encoding": "utf-8"})
    docs = loader.load()
    print(f"Đã load {len(docs)} tài liệu")

    # === BƯỚC 2: Chia nhỏ tài liệu (chunking) ===
    # Tại sao phải chia nhỏ?
    # - LLM có giới hạn context length
    # - Chunk nhỏ → tìm kiếm chính xác hơn
    # - chunk_size=500: mỗi chunk tối đa 500 ký tự
    # - chunk_overlap=50: 2 chunk liền kề overlap 50 ký tự để không mất ngữ cảnh
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ".", " "]  # ưu tiên cắt theo đoạn > dòng > câu > từ
    )
    chunks = splitter.split_documents(docs)
    print(f"Chia thành {len(chunks)} chunks")

    # === BƯỚC 3: Tạo embeddings ===
    # Embedding = biến text thành vector số (mảng 384 số thực)
    # Các câu có nghĩa giống nhau → vector gần nhau
    # Model: all-MiniLM-L6-v2 (nhẹ, nhanh, miễn phí, chạy local)
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    texts = [chunk.page_content for chunk in chunks]
    vectors = model.encode(texts)
    print(f"Đã tạo {len(vectors)} vectors, mỗi vector có {len(vectors[0])} chiều")

    # === BƯỚC 4: Lưu vào Qdrant (vector database) ===
    # Qdrant lưu vectors + metadata, cho phép tìm kiếm theo similarity
    # path="./qdrant_db" → lưu local trên máy, không cần server
    client = QdrantClient(path="./qdrant_db")

    # Tạo collection (giống như tạo table trong SQL)
    collection_name = "documents"

    # Xóa collection cũ nếu có (để chạy lại không bị lỗi)
    if client.collection_exists(collection_name):
        client.delete_collection(collection_name)

    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(
            size=384,              # kích thước vector (MiniLM = 384)
            distance=Distance.COSINE  # đo similarity bằng cosine
        ),
    )

    # Thêm từng chunk vào database
    points = []
    for i, (chunk, vector) in enumerate(zip(chunks, vectors)):
        points.append(PointStruct(
            id=i,
            vector=vector.tolist(),
            payload={"text": chunk.page_content, "source": chunk.metadata.get("source", "")}
        ))

    client.upsert(collection_name=collection_name, points=points)
    print(f"Đã lưu {len(points)} chunks vào Qdrant")


if __name__ == "__main__":
    ingest_documents()