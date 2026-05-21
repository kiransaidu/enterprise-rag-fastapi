
import streamlit as st
import requests

BASE_URL = "http://127.0.0.1:8000"

# -----------------------------
# PAGE CONFIG
# -----------------------------

st.set_page_config(
    page_title="Enterprise RAG Chatbot",
    page_icon="🤖",
    layout="wide"
)

# -----------------------------
# SESSION STATES
# -----------------------------

if "page" not in st.session_state:
    st.session_state.page = "home"

if "token" not in st.session_state:
    st.session_state.token = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# -----------------------------
# CUSTOM CSS
# -----------------------------

st.markdown("""
<style>

.main {
    background-color: #0E1117;
    color: white;
}

.stButton>button {
    width: 100%;
    border-radius: 10px;
    height: 45px;
    font-size: 16px;
}

.chat-user {
    background-color: #1E293B;
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 10px;
}

.chat-bot {
    background-color: #111827;
    padding: 12px;
    border-radius: 10px;
    margin-bottom: 20px;
}

</style>
""", unsafe_allow_html=True)

# -----------------------------
# HOME PAGE
# -----------------------------

if st.session_state.page == "home":

    st.title("🤖 Enterprise RAG Chatbot")

    st.markdown("### Welcome to Enterprise RAG Chatbot")

    st.write("""
    Upload PDFs and ask AI-powered questions using Retrieval-Augmented Generation (RAG).
    """)

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Login"):
            st.session_state.page = "login"
            st.rerun()

    with col2:
        if st.button("Register"):
            st.session_state.page = "register"
            st.rerun()

# -----------------------------
# REGISTER PAGE
# -----------------------------


elif st.session_state.page == "register":

    st.title("📝 Register")

    username = st.text_input("Username")
    email = st.text_input("Email")
    password = st.text_input("Password", type="password")

    if "register_success" not in st.session_state:
        st.session_state.register_success = False

    if st.button("Register"):

        payload = {
            "username": username,
            "email": email,
            "password": password
        }

        response = requests.post(
            f"{BASE_URL}/register",
            json=payload
        )

        if response.status_code == 200:

            st.session_state.register_success = True

        else:
            st.error(response.text)

    # SUCCESS MESSAGE
    if st.session_state.register_success:

        st.success("✅ Registration Successful")

        if st.button("Go To Login"):

            st.session_state.page = "login"

            st.session_state.register_success = False

            st.rerun()

    if st.button("Back To Home"):

        st.session_state.page = "home"

        st.rerun()


# -----------------------------
# LOGIN PAGE
# -----------------------------

elif st.session_state.page == "login":

    st.title("🔐 Login")

    login_username = st.text_input("Username")
    login_password = st.text_input(
        "Password",
        type="password"
    )

    if st.button("Login"):

        response = requests.post(
            f"{BASE_URL}/login",
            data={
                "username": login_username,
                "password": login_password
            }
        )

        if response.status_code == 200:

            token = response.json()["access_token"]

            st.session_state.token = token

            st.success("✅ Login Successful")

            st.session_state.page = "upload"

            st.rerun()

        else:
            st.error("❌ Invalid Username or Password")

    st.markdown("### New User?")

    if st.button("Go To Register"):
        st.session_state.page = "register"
        st.rerun()

# -----------------------------
# UPLOAD PAGE
# -----------------------------


elif st.session_state.page == "upload":

    st.title("🤖 Enterprise RAG Chatbot")

    # LOGOUT BUTTON
    col1, col2 = st.columns([8, 2])

    with col2:
        if st.button("Logout"):

            st.session_state.token = None
            st.session_state.chat_history = []
            st.session_state.page = "home"

            st.rerun()

    st.markdown("---")

    # PDF UPLOAD STATE
    if "pdf_uploaded" not in st.session_state:
        st.session_state.pdf_uploaded = False

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # -----------------------------
    # PDF UPLOAD SECTION
    # -----------------------------

    st.subheader("📄 Upload PDF")

    uploaded_file = st.file_uploader(
        "Choose PDF File",
        type=["pdf"]
    )

    if uploaded_file is not None:

        if st.button("Upload PDF"):

            headers = {
                "Authorization": f"Bearer {st.session_state.token}"
            }

            files = {
                "file": (
                    uploaded_file.name,
                    uploaded_file,
                    "application/pdf"
                )
            }

            with st.spinner("Processing PDF..."):

                response = requests.post(
                    f"{BASE_URL}/upload-pdf",
                    headers=headers,
                    files=files
                )

            if response.status_code == 200:

                result = response.json()

                st.session_state.pdf_uploaded = True

                st.success("✅ PDF Uploaded Successfully")

                st.write(
                    f"Chunks Created: {result['chunks']}"
                )

            else:
                st.error(response.text)

    st.markdown("---")

    # -----------------------------
    # CHAT SECTION
    # -----------------------------

    if st.session_state.pdf_uploaded:

        st.subheader("💬 Ask Questions")

        # SHOW CHAT HISTORY
        for chat in st.session_state.chat_history:

            st.markdown(
                f"""
                <div class="chat-user">
                👤 <b>You:</b><br>{chat['question']}
                </div>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                f"""
                <div class="chat-bot">
                🤖 <b>AI:</b><br>{chat['answer']}
                </div>
                """,
                unsafe_allow_html=True
            )

        # CHAT INPUT
        question = st.chat_input(
            "Ask a question about your PDF"
        )

        if question:

            headers = {
                "Authorization": f"Bearer {st.session_state.token}"
            }

            params = {
                "query": question
            }

            with st.spinner("Thinking..."):

                response = requests.get(
                    f"{BASE_URL}/ask",
                    headers=headers,
                    params=params
                )

            if response.status_code == 200:

                result = response.json()

                answer = result["answer"]

                st.session_state.chat_history.append({
                    "question": question,
                    "answer": answer
                })

                st.rerun()

            else:
                st.error(response.text)




# -----------------------------
# CHAT PAGE
# -----------------------------

elif st.session_state.page == "chat":

    st.title("💬 Enterprise RAG Chatbot")

    # Logout button
    col1, col2 = st.columns([8, 2])

    with col2:
        if st.button("Logout"):

            st.session_state.token = None
            st.session_state.chat_history = []
            st.session_state.page = "home"

            st.rerun()

    st.markdown("---")

    # Chat History
    for chat in st.session_state.chat_history:

        st.markdown(
            f"""
            <div class="chat-user">
            👤 <b>You:</b><br>{chat['question']}
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
            <div class="chat-bot">
            🤖 <b>AI:</b><br>{chat['answer']}
            </div>
            """,
            unsafe_allow_html=True
        )

    # User Question
    question = st.chat_input("Ask a question about your PDF")

    if question:

        headers = {
            "Authorization": f"Bearer {st.session_state.token}"
        }

        params = {
            "query": question
        }

        with st.spinner("Thinking..."):

            response = requests.get(
                f"{BASE_URL}/ask",
                headers=headers,
                params=params
            )

        if response.status_code == 200:

            result = response.json()

            answer = result["answer"]

            st.session_state.chat_history.append({
                "question": question,
                "answer": answer
            })

            st.rerun()

        else:
            st.error(response.text)

