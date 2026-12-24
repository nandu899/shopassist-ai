import streamlit as st
import requests

st.title("ShopAssist AI")
st.caption("AI-powered customer support assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

if prompt := st.chat_input("How can I help you?"):

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.write(prompt)

    try:
        response = requests.post(
            "http://localhost:8000/chat",
            json={"message": prompt},
            timeout=600
        )
        response.raise_for_status()
        answer = response.json()["answer"]

    except requests.RequestException:
        answer = "Support is temporarily unavailable."

    with st.chat_message("assistant"):
        st.write(answer)

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })