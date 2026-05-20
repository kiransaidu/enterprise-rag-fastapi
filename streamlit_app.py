import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.title("Enterprise RAG Chatbot")

# --------------------------------
# Session State
# --------------------------------

if "token" not in st.session_state:
    st.session_state.token = None

# --------------------------------
# Register Section
# --------------------------------

st.header("Register")

register_username = st.text_input(
    "Username"
)

register_email = st.text_input(
    "Email"
)

register_password = st.text_input(
    "Password",
    type="password"
)

if st.button("Register"):

    register_data = {
        "username": register_username,
        "email": register_email,
        "password": register_password
    }

    response = requests.post(
        f"{API_URL}/register",
        json=register_data
    )

    if response.status_code == 200:
        st.success("Registered Successfully")

    else:
        st.error(response.text)

# --------------------------------
# Login Section
# --------------------------------


if st.button("Login"):

    response = requests.post(
        "http://127.0.0.1:8000/login",
        data={
            "username": login_username,
            "password": login_password
        }
    )

    data = response.json()

    if response.status_code == 200 and "access_token" in data:

        st.success("Login Successful")

        st.session_state.token = data["access_token"]

    else:
        st.error(data)

# --------------------------------
# Protected APIs
# --------------------------------

if st.session_state.token:

    headers = {
        "Authorization": f"Bearer {st.session_state.token}"
    }

    st.header("Upload PDF")

    uploaded_file = st.file_uploader(
        "Upload PDF",
        type=["pdf"]
    )

    if uploaded_file is not None:

        files = {
            "file": (
                uploaded_file.name,
                uploaded_file,
                "application/pdf"
            )
        }

        response = requests.post(
            f"{API_URL}/upload-pdf",
            files=files,
            headers=headers
        )

        if response.status_code == 200:

            st.success("PDF Uploaded Successfully")

            st.json(response.json())

        else:

            st.error(response.text)

    # --------------------------------
    # Ask Questions
    # --------------------------------

    st.header("Ask Questions")

    question = st.text_input(
        "Enter your question"
    )

    if st.button("Ask AI"):

        response = requests.get(
            f"{API_URL}/ask",
            params={"query": question},
            headers=headers
        )

        if response.status_code == 200:

            data = response.json()

            st.subheader("AI Answer")

            st.write(data["answer"])

        else:

            st.error(response.text)