import streamlit as st
import requests
from components import (
    render_chat_history, render_profile_sidebar,
    render_thread_list, render_message,
)

API_BASE = "http://127.0.0.1:8000/api"

st.set_page_config(
    page_title="MediBot",
    page_icon="🏥",
    layout="wide",
)


# ─────────────────────────────────────────────────────────
#  API helper class
# ─────────────────────────────────────────────────────────
class API:
    def get_profile(self):
        r = requests.get(f"{API_BASE}/profile")
        return r.json() if r.ok else {}

    def update_profile(self, **kwargs):
        requests.patch(f"{API_BASE}/profile", json=kwargs)

    def add_condition(self, condition):
        requests.post(f"{API_BASE}/profile/conditions", json={"condition": condition})

    def remove_condition(self, condition):
        requests.delete(f"{API_BASE}/profile/conditions/{condition}")

    def add_medication(self, medication):
        requests.post(f"{API_BASE}/profile/medications", json={"medication": medication})

    def remove_medication(self, medication):
        requests.delete(f"{API_BASE}/profile/medications/{medication}")

    def add_allergy(self, allergy):
        requests.post(f"{API_BASE}/profile/allergies", json={"allergy": allergy})

    def remove_allergy(self, allergy):
        requests.delete(f"{API_BASE}/profile/allergies/{allergy}")

    def list_threads(self):
        r = requests.get(f"{API_BASE}/threads")
        return r.json() if r.ok else []

    def create_thread(self, title=None):
        r = requests.post(f"{API_BASE}/threads", json={"title": title})
        return r.json() if r.ok else None

    def get_thread(self, thread_id):
        r = requests.get(f"{API_BASE}/threads/{thread_id}")
        return r.json() if r.ok else None

    def delete_thread(self, thread_id):
        requests.delete(f"{API_BASE}/threads/{thread_id}")

    def chat(self, thread_id, message):
        r = requests.post(
            f"{API_BASE}/chat",
            json={"thread_id": thread_id, "message": message},
        )
        return r.json().get("reply", "Error getting response.") if r.ok else  f"API error: {r.status_code} - {r.text}"


api = API()


# ─────────────────────────────────────────────────────────
#  Session state init
# ─────────────────────────────────────────────────────────
if "current_thread_id" not in st.session_state:
    st.session_state.current_thread_id = None
if "messages" not in st.session_state:
    st.session_state.messages = []


# ─────────────────────────────────────────────────────────
#  Sidebar — Profile + Threads
# ─────────────────────────────────────────────────────────
with st.sidebar:
    st.title("🏥 MediBot")

    # New conversation button
    if st.button("➕ New Conversation", use_container_width=True):
        thread = api.create_thread()
        if thread:
            st.session_state.current_thread_id = thread["thread_id"]
            st.session_state.messages = []
            st.rerun()

    # Thread list
    threads = api.list_threads()

    def on_select(thread_id):
        st.session_state.current_thread_id = thread_id
        thread = api.get_thread(thread_id)
        st.session_state.messages = thread.get("messages", []) if thread else []
        st.rerun()

    def on_delete(thread_id):
        api.delete_thread(thread_id)
        if st.session_state.current_thread_id == thread_id:
            st.session_state.current_thread_id = None
            st.session_state.messages = []
        st.rerun()

    render_thread_list(
        threads,
        st.session_state.current_thread_id or "",
        on_select,
        on_delete,
    )

    # Medical profile
    profile = api.get_profile()
    render_profile_sidebar(profile, api)


# ─────────────────────────────────────────────────────────
#  Main chat area
# ─────────────────────────────────────────────────────────
if not st.session_state.current_thread_id:
    st.markdown("## 👋 Welcome to MediBot")
    st.markdown(
        "Your personal medical assistant. "
        "Click **➕ New Conversation** in the sidebar to get started."
    )
    st.info(
        "💡 Set up your medical profile in the sidebar so MediBot can "
        "give you personalised answers about your conditions and medications."
    )
else:
    # Load messages if state is empty (e.g. on page refresh)
    if not st.session_state.messages:
        thread = api.get_thread(st.session_state.current_thread_id)
        if thread:
            st.session_state.messages = thread.get("messages", [])

    # Render history
    render_chat_history(st.session_state.messages)

    # Chat input
    if prompt := st.chat_input("Ask me about your health..."):
        # Show user message immediately
        render_message("user", prompt)

        with st.spinner("MediBot is thinking..."):
            reply = api.chat(st.session_state.current_thread_id, prompt)

        # Update local state
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.messages.append({"role": "assistant", "content": reply})

        render_message("assistant", reply)
        st.rerun()