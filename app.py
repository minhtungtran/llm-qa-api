"""
app.py - Giao diện chat đơn giản bằng Streamlit
"""

import streamlit as st
from src.retriever import search
from src.llm import generate_answer

st.set_page_config(page_title="Financial Q&A", page_icon="💰")
st.title("💰 Financial Q&A")
st.caption("Hệ thống hỏi đáp tài chính sử dụng RAG + Gemini")

# Lịch sử chat
if "messages" not in st.session_state:
    st.session_state.messages = []

# Hiển thị lịch sử
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Nhận câu hỏi
if question := st.chat_input("Hỏi gì đó về tài chính..."):
    # Hiển thị câu hỏi
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    # Xử lý
    with st.chat_message("assistant"):
        with st.spinner("Đang tìm kiếm..."):
            results = search(question, top_k=3)
            answer = generate_answer(question, results)

        st.markdown(answer)

        # Hiển thị sources
        with st.expander(" Nguồn tài liệu"):
            for r in results:
                st.markdown(f"- **Score {r['score']:.4f}**: {r['text'][:100]}...")

    st.session_state.messages.append({"role": "assistant", "content": answer})