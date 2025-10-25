import streamlit as st
import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
import sqlite3
from datetime import datetime
from fintech_langgraph.knowledge_base.chroma_manager import ChromaManager
from fintech_langgraph.utils.file_utils import is_valid_text_file, ensure_directory
import os
from dotenv import load_dotenv
import logging
import traceback

# --------------------------------------------------
# Logging Configuration
# --------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('fintech_app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# --------------------------------------------------
# Load Environment Variables
# --------------------------------------------------
logger.info("Loading environment variables...")
load_dotenv()
logger.info("Environment variables loaded")

# --------------------------------------------------
# Session States Initialization
# --------------------------------------------------
logger.info("Initializing session states...")
if 'user_email' not in st.session_state:
    st.session_state.user_email = None
if 'previous_user_type' not in st.session_state:
    st.session_state.previous_user_type = None
if 'chroma_manager' not in st.session_state:
    logger.info("Initializing ChromaManager...")
    st.session_state.chroma_manager = ChromaManager()
    logger.info("ChromaManager initialized")

# --------------------------------------------------
# Helper Functions
# --------------------------------------------------
def verify_user(email):
    """Placeholder function to verify user email in database"""
    logger.info(f"Verifying user email: {email}")
    try:
        conn = sqlite3.connect('fintech.db')
        cursor = conn.cursor()
        cursor.execute('SELECT user_id FROM users WHERE email = ?', (email,))
        result = cursor.fetchone()
        conn.close()
        if result:
            logger.info(f"User verification successful for email: {email}")
        else:
            logger.warning(f"User verification failed for email: {email}")
        return result is not None
    except Exception as e:
        logger.error(f"Error verifying user: {str(e)}", exc_info=True)
        return False

def upload_to_rag(file):
    """Handle file upload to RAG system using LangChain"""
    logger.info(f"Processing file upload: {file.name}")
    if not is_valid_text_file(file.name):
        return "Error: Only .txt files are supported"
    try:
        content = file.getvalue()
        result = st.session_state.chroma_manager.add_document(file.name, content)
        return result
    except Exception as e:
        logger.error(f"Error processing file: {str(e)}", exc_info=True)
        return f"Error processing file: {str(e)}"

# --------------------------------------------------
# Sidebar Configuration
# --------------------------------------------------
with st.sidebar:
    st.title("Fintech Assistant")

    user_type = st.radio(
        "Select User Type",
        ["User", "Admin"],
        key="user_type"
    )

    if st.session_state.previous_user_type != user_type:
        st.session_state.user_email = None
        st.session_state.previous_user_type = user_type

    if user_type == "User":
        email = st.text_input("Enter your email")
        if email and st.button("Login"):
            if verify_user(email):
                st.session_state.user_email = email
                st.success(f"Logged in as {email}")
            else:
                st.error("Invalid email. Please try again.")

    elif user_type == "Admin":
        uploaded_file = st.file_uploader("Upload knowledge base file", type=['txt'])
        if uploaded_file is not None:
            if st.button("Process File"):
                result = upload_to_rag(uploaded_file)
                st.success(result)
                st.subheader("Current Knowledge Base Documents")
                try:
                    unique_docs = st.session_state.chroma_manager.get_unique_documents()
                    for doc in unique_docs:
                        st.write(f"- {doc['source']} ({doc['chunk_count']} chunks)")
                        with st.expander("Preview first chunk"):
                            st.write(doc['first_chunk'])
                except Exception as e:
                    st.error(f"Error displaying documents: {str(e)}")

# --------------------------------------------------
# Main Content
# --------------------------------------------------
st.title("Fintech Portfolio Assistant")

if st.session_state.user_email:
    st.write(f"Welcome, {st.session_state.user_email}!")

    st.subheader("Your Portfolios")
    st.write("Portfolio information will be displayed here")

    st.subheader("Market Analysis")
    st.write("Market analysis will be displayed here")

    st.subheader("Investment Recommendations")
    st.write("Recommendations will be displayed here")

    # -------------------- Chat Section --------------------
    # -------------------- Chat Section --------------------
from fintech_langgraph.utils.agents import create_portfolio_manager_agent
from langchain_core.messages import HumanMessage, AIMessage

st.markdown("### 💬 Chat with Fintech Portfolio Assistant")

agent = create_portfolio_manager_agent()

# Initialize chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Display previous chat messages
for msg_type, msg_text in st.session_state.chat_history:
    if msg_type == "human":
        with st.chat_message("user"):
            st.markdown(msg_text)
    else:
        with st.chat_message("assistant"):
            st.markdown(msg_text)

# Chat input (like a chat box)
if user_query := st.chat_input("Ask me anything about investments or portfolios..."):
    with st.chat_message("user"):
        st.markdown(user_query)

    # Prepare chat history for agent
    chat_messages = []
    for msg_type, msg_text in st.session_state.chat_history:
        if msg_type == "human":
            chat_messages.append(HumanMessage(content=msg_text))
        else:
            chat_messages.append(AIMessage(content=msg_text))

    with st.chat_message("assistant"):
        with st.spinner("Analyzing..."):
            response = agent.invoke({
                "input": user_query,
                "chat_history": chat_messages
            })
            st.markdown(response["output"])

    # Save both sides to session
    st.session_state.chat_history.append(("human", user_query))
    st.session_state.chat_history.append(("ai", response["output"]))
