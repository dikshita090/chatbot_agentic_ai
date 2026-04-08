from dotenv import load_dotenv
import streamlit as st
from langchain_groq import ChatGroq

# -----------------------
# Load environment vars
# -----------------------
load_dotenv()

# -----------------------
# Streamlit page setup
# -----------------------
st.set_page_config(
    page_title="Chatbot",
    page_icon="🤖",
    layout="centered",
)
st.title("💬 Generative AI Chatbot")

# -----------------------
# Chat history management
# -----------------------
if "all_chats" not in st.session_state:
    st.session_state.all_chats = {}  # {chat_name: [messages]}
if "current_chat" not in st.session_state:
    st.session_state.current_chat = "New Chat"
    st.session_state.all_chats[st.session_state.current_chat] = []

# Sidebar: list chats
st.sidebar.title("📜 Conversations")
chat_names = list(st.session_state.all_chats.keys())
selected_chat = st.sidebar.selectbox("Select a chat", chat_names)

# Switch to selected chat
if selected_chat != st.session_state.current_chat:
    st.session_state.current_chat = selected_chat

# Start new chat
if st.sidebar.button("➕ New Chat"):
    new_name = f"Chat {len(st.session_state.all_chats) + 1}"
    st.session_state.all_chats[new_name] = []
    st.session_state.current_chat = new_name

# Shortcut to current history
chat_history = st.session_state.all_chats[st.session_state.current_chat]

# Download chat (make sure it's not empty)
if chat_history:
    download_text = "\n".join(
        [f"{m['role'].capitalize()}: {m['content']}" for m in chat_history]
    )
else:
    download_text = "No messages yet."

st.sidebar.download_button(
    "⬇️ Download Chat",
    data=download_text,
    file_name=f"{st.session_state.current_chat}.txt",
)

# -----------------------
# Show chat history
# -----------------------
for message in chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -----------------------
# LLM init
# -----------------------
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.0,
)

# -----------------------
# Input box
# -----------------------
user_prompt = st.chat_input("Ask Chatbot...")

if user_prompt:
    # show + save user message
    st.chat_message("user").markdown(user_prompt)
    chat_history.append({"role": "user", "content": user_prompt})

    # get response
    response = llm.invoke(
        input=[
            {"role": "system", "content": "You are a helpful assistant"},
            *chat_history,
        ]
    )
    assistant_response = response.content
    chat_history.append({"role": "assistant", "content": assistant_response})

    # show response
    with st.chat_message("assistant"):
        st.markdown(assistant_response)
