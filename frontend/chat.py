import streamlit as st
import requests

API_URL = "http://localhost:8000"

st.title("ShopAssist AI")

st.caption("AI customer support assistant")


if "messages" not in st.session_state:

    st.session_state.messages = []


if "return_offer" not in st.session_state:

    st.session_state.return_offer = None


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
            f"{API_URL}/chat",
            json={"message": prompt},
            timeout=60
        )

        response.raise_for_status()

        result = response.json()

        answer = result["answer"]

        st.session_state.return_offer = result.get(
            "return_offer"
        )

    except requests.RequestException:

        answer = "Support is temporarily unavailable."

        st.session_state.return_offer = None

    st.session_state.messages.append({
        "role": "assistant",
        "content": answer
    })

    with st.chat_message("assistant"):

        st.write(answer)


offer = st.session_state.return_offer


if offer:

    with st.form("return_confirmation"):

        st.subheader("Confirm Product Return")

        st.write(
            f'Order: {offer["order_id"]}'
        )

        st.write(
            f'Product: {offer["product_name"]}'
        )

        reason = st.selectbox(
            "Return reason",
            [
                "DAMAGED",
                "WRONG_PRODUCT",
                "CHANGED_MIND"
            ]
        )

        condition_confirmed = st.checkbox(
            offer["condition_requirement"]
        )

        confirm = st.form_submit_button(
            "Confirm return request"
        )

        if confirm:

            if not condition_confirmed:

                st.error(
                    "Please confirm the return conditions."
                )

            else:

                try:

                    response = requests.post(

                        f"{API_URL}/returns/confirm",

                        json={
                            "order_id": offer["order_id"],
                            "reason": reason,
                            "confirmed": True,
                            "condition_confirmed": True
                        },

                        timeout=30
                    )

                    if response.status_code == 200:

                        result = response.json()

                        answer = (
                            "Your return request is recorded. "
                            f'Reference: {result["return_id"]}'
                        )

                        st.session_state.messages.append({
                            "role": "assistant",
                            "content": answer
                        })

                        st.session_state.return_offer = None

                        st.rerun()

                    else:

                        st.error(
                            "Return cannot be completed. "
                            "Please contact support."
                        )

                except requests.RequestException:

                    st.error(
                        "Return service is unavailable."
                    )