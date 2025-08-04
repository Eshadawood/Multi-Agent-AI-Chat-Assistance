import streamlit as st
import requests

API_URL =  "http://127.0.0.1:8000/api/agent/task"

st.set_page_config(page_title="🤖 Multi-Agent Chat Assistant")

st.title("🤖 Multi-Agent Chat Assistant")

# Initialize session state variables
if "task_selected" not in st.session_state:
    st.session_state.task_selected = None
if "messages" not in st.session_state:
    st.session_state.messages = []

# Task selection UI - only show if no task selected yet
if not st.session_state.task_selected:
    st.subheader("What would you like to do?")
    task_option = st.selectbox(
        "Choose your task",
        ("Select...", "QA", "Summarize", "Web Search", "Task Planner", "Base Agent")
    )
    if task_option != "Select...":
        # Normalize task for backend API
        st.session_state.task_selected = task_option.lower().replace(" ", "_")
        st.rerun()  # <-- use rerun() instead of st.experimental_rerun()

else:
    st.info(f"🔁 You selected: **{st.session_state.task_selected.replace('_', ' ').title()}**")

    # Display chat messages history
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Chat input box, placeholder changes dynamically with task name
    user_input = st.chat_input(f"Enter your query for {st.session_state.task_selected.replace('_', ' ').title()} agent...")

    if user_input:
        # Append user message to history and show it immediately
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        # Call backend API to get agent response
        try:
            payload = {"task": st.session_state.task_selected, "query": user_input}
            response = requests.post(API_URL, json=payload, timeout=20)
            if response.status_code == 200:
                result = response.json().get("response", "No response from agent.")
            else:
                # Show detailed error if available
                detail = response.json().get('detail', 'Unknown error')
                result = f"❌ Error {response.status_code}: {detail}"
        except Exception as e:
            result = f"⚠️ Connection Error: {str(e)}"

        # Append agent response to history and show it
        st.session_state.messages.append({"role": "assistant", "content": result})
        with st.chat_message("assistant"):
            st.markdown(result)

    # Button to reset and change task, clears history
    if st.button("🔁 Change Task"):
        st.session_state.task_selected = None
        st.session_state.messages = []
        st.rerun()  # <-- use rerun() here too
