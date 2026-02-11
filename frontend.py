import streamlit as st
from backend_langgraph import chatbot
from langchain_core.messages import HumanMessage

CONFIG = {'configurable': {'thread_id': '1'}}

if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

# Display previous chat messages
for message in st.session_state["message_history"]:
    with st.chat_message(message["role"]):
        st.text(message["content"])

user_input = st.chat_input("Type here")

if user_input:

    # Add user message to UI history
    st.session_state["message_history"].append(
        {"role": "user", "content": user_input}
    )

    with st.chat_message("user"):
        st.text(user_input)

    # Invoke LangGraph
    response = chatbot.invoke(
        {"message_history": [HumanMessage(content=user_input)]},
        config=CONFIG
    )

    ai_message = response["message_history"][-1].content

    # Add AI response to UI history
    st.session_state["message_history"].append(
        {"role": "assistant", "content": ai_message}
    )

    with st.chat_message("assistant"):
        st.text(ai_message)
