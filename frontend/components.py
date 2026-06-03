import streamlit as st
from typing import List, Dict


def render_message(role: str, content: str) -> None:
    """Render a single chat message bubble."""
    if role == "user":
        with st.chat_message("user", avatar="🧑"):
            st.markdown(content)
    else:
        with st.chat_message("assistant", avatar="🤖"):
            st.markdown(content)


def render_chat_history(messages: List[Dict]) -> None:
    """Render all messages in a thread."""
    if not messages:
        st.info("No messages yet. Start the conversation below!")
        return
    for msg in messages:
        render_message(msg["role"], msg["content"])


def render_profile_sidebar(profile: Dict, api) -> None:
    """
    Render the user medical profile in the sidebar with
    add/remove controls for conditions, medications, allergies.
    """
    st.sidebar.markdown("---")
    st.sidebar.subheader("👤 Medical Profile")

    # Basic info
    with st.sidebar.expander("Basic Info", expanded=False):
        name = st.text_input("Name", value=profile.get("name", ""), key="profile_name")
        age = st.text_input("Age", value=profile.get("age", ""), key="profile_age")
        notes = st.text_area("Notes", value=profile.get("notes", ""), key="profile_notes")
        if st.button("Save Info"):
            api.update_profile(name=name, age=age, notes=notes)
            st.success("Profile updated!")
            st.rerun()

    # Conditions
    with st.sidebar.expander(f"🩺 Conditions ({len(profile.get('conditions', []))})", expanded=True):
        for cond in profile.get("conditions", []):
            col1, col2 = st.columns([4, 1])
            col1.markdown(f"• {cond}")
            if col2.button("✕", key=f"del_cond_{cond}"):
                api.remove_condition(cond)
                st.rerun()
        new_cond = st.text_input("Add condition", key="new_condition")
        if st.button("Add", key="add_condition_btn") and new_cond:
            api.add_condition(new_cond)
            st.rerun()

    # Medications
    with st.sidebar.expander(f"💊 Medications ({len(profile.get('medications', []))})", expanded=True):
        for med in profile.get("medications", []):
            col1, col2 = st.columns([4, 1])
            col1.markdown(f"• {med}")
            if col2.button("✕", key=f"del_med_{med}"):
                api.remove_medication(med)
                st.rerun()
        new_med = st.text_input("Add medication", key="new_medication")
        if st.button("Add", key="add_medication_btn") and new_med:
            api.add_medication(new_med)
            st.rerun()

    # Allergies
    with st.sidebar.expander(f"⚠️ Allergies ({len(profile.get('allergies', []))})", expanded=True):
        for allergy in profile.get("allergies", []):
            col1, col2 = st.columns([4, 1])
            col1.markdown(f"• {allergy}")
            if col2.button("✕", key=f"del_allergy_{allergy}"):
                api.remove_allergy(allergy)
                st.rerun()
        new_allergy = st.text_input("Add allergy", key="new_allergy")
        if st.button("Add", key="add_allergy_btn") and new_allergy:
            api.add_allergy(new_allergy)
            st.rerun()


def render_thread_list(threads: List[Dict], current_thread_id: str, on_select, on_delete) -> None:
    """Render thread list in sidebar."""
    st.sidebar.markdown("---")
    st.sidebar.subheader("💬 Conversations")
    if not threads:
        st.sidebar.info("No conversations yet.")
        return
    for thread in threads:
        col1, col2 = st.sidebar.columns([4, 1])
        label = f"{'▶ ' if thread['thread_id'] == current_thread_id else ''}{thread['title']}"
        if col1.button(label, key=f"thread_{thread['thread_id']}"):
            on_select(thread["thread_id"])
        if col2.button("🗑", key=f"del_thread_{thread['thread_id']}"):
            on_delete(thread["thread_id"])