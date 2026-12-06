
import json
import uuid

from datetime import datetime
from pathlib import Path

import streamlit as st


DATA_DIR = Path(__file__).resolve().parent.parent / "data"

HISTORY_FILE = DATA_DIR / "conversations.json"


def get_current_time():

    return datetime.now().strftime("%Y-%m-%d %H:%M")


def ensure_history_file():

    DATA_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    if not HISTORY_FILE.exists():

        HISTORY_FILE.write_text(
            "[]",
            encoding="utf-8"
        )


def read_history():

    ensure_history_file()

    try:

        data = json.loads(
            HISTORY_FILE.read_text(
                encoding="utf-8"
            )
        )

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):

        return []


def write_history(conversations):

    ensure_history_file()

    HISTORY_FILE.write_text(
        json.dumps(
            conversations,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )


def initialize_chat():

    defaults = {
        "messages": [],
        "conversations": read_history(),
        "active_conversation_id": None,
        "total_requests": 0,
        "pending_prompt": None,

        "page": "Workspace",
        "sidebar_navigation": "Workspace",
        "top_navigation": "Workspace",

        "generation_max_tokens": 400,
        "generation_temperature": 0.5,
        "generation_top_p": 0.9,

        "nova_model_loaded": False
    }

    for key, value in defaults.items():

        if key not in st.session_state:

            st.session_state[key] = value


def add_message(role, content):

    st.session_state.messages.append({
        "role": role,
        "content": content
    })


def save_current_conversation():

    messages = st.session_state.messages

    if not messages:
        return

    conversations = read_history()

    active_id = st.session_state.active_conversation_id

    item = next(
        (
            conversation
            for conversation in conversations
            if conversation.get("id") == active_id
        ),
        None
    )

    if item is None:

        active_id = str(uuid.uuid4())

        st.session_state.active_conversation_id = active_id

        first_message = next(
            (
                message["content"]
                for message in messages
                if message["role"] == "user"
            ),
            "New conversation"
        )

        title = first_message.strip().replace("\n", " ")

        if len(title) > 55:

            title = title[:52] + "..."

        item = {
            "id": active_id,
            "title": title or "New conversation",
            "created": get_current_time(),
            "updated": get_current_time(),
            "messages": []
        }

        conversations.insert(0, item)

    item["messages"] = list(messages)

    item["updated"] = get_current_time()

    conversations = conversations[:100]

    write_history(conversations)

    st.session_state.conversations = conversations


def new_chat():

    save_current_conversation()

    st.session_state.messages = []

    st.session_state.active_conversation_id = None

    st.session_state.pending_prompt = None


def load_conversation(conversation_id):

    conversations = read_history()

    item = next(
        (
            conversation
            for conversation in conversations
            if conversation.get("id") == conversation_id
        ),
        None
    )

    if item:

        st.session_state.messages = list(
            item.get("messages", [])
        )

        st.session_state.active_conversation_id = conversation_id


def delete_conversation(conversation_id):

    conversations = [
        conversation
        for conversation in read_history()
        if conversation.get("id") != conversation_id
    ]

    write_history(conversations)

    st.session_state.conversations = conversations

    if st.session_state.active_conversation_id == conversation_id:

        st.session_state.messages = []

        st.session_state.active_conversation_id = None


def clear_all_history():

    write_history([])

    st.session_state.conversations = []

    st.session_state.messages = []

    st.session_state.active_conversation_id = None

    st.session_state.pending_prompt = None
