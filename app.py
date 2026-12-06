
import html
from textwrap import dedent

import streamlit as st

from config import (
    MODEL_NAME,
    MAX_NEW_TOKENS,
    MAX_INPUT_TOKENS,
    MAX_HISTORY,
    TEMPERATURE,
    TOP_P
)

from chatbot.model_loader import load_chatbot_model

from chatbot.response_generator import generate_response

from utils.chat_history import (
    initialize_chat,
    add_message,
    save_current_conversation,
    new_chat,
    load_conversation,
    delete_conversation,
    clear_all_history
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="NOVA AI | Intelligent Workspace",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)


PAGES = [
    "Workspace",
    "Code Studio",
    "Knowledge Hub",
    "History",
    "Settings"
]


# =========================================================
# PROFESSIONAL DASHBOARD DESIGN
# =========================================================

CSS = """
<style>

:root {
    --nova-bg: #0B1220;
    --nova-panel: #111E2E;
    --nova-card: #15263A;
    --nova-teal: #22D3C5;
    --nova-coral: #FF8A65;
    --nova-white: #F5F7FA;
    --nova-muted: #94A8BA;
}

.stApp {
    background: var(--nova-bg);
    color: var(--nova-white);
}

.block-container {
    max-width: 1480px;
    padding-top: 1.2rem;
    padding-bottom: 3rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

footer,
#MainMenu {
    visibility: hidden;
}

section[data-testid="stSidebar"] {
    background: #0E1B2B;
    border-right: 1px solid rgba(148,168,186,.15);
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.4rem;
}

.brand {
    font-size: 29px;
    font-weight: 850;
    letter-spacing: -1px;
    color: #F5F7FA;
}

.brand-symbol {
    color: #22D3C5;
}

.brand-subtitle {
    color: #8298AB;
    font-size: 10px;
    font-weight: 750;
    letter-spacing: 2.2px;
    margin-top: 5px;
}

.hero {
    padding: 25px 0;
}

.hero-label {
    color: #22D3C5;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero-title {
    font-size: clamp(34px,4vw,49px);
    line-height: 1.12;
    font-weight: 850;
    letter-spacing: -1.8px;
    color: #F5F7FA;
    margin-top: 15px;
}

.hero-accent {
    color: #22D3C5;
}

.hero-description {
    color: #94A8BA;
    font-size: 14px;
    line-height: 1.8;
    max-width: 690px;
    margin-top: 13px;
}

.status {
    display: inline-block;
    border: 1px solid rgba(34,211,197,.3);
    background: rgba(34,211,197,.08);
    padding: 7px 11px;
    border-radius: 7px;
    color: #22D3C5;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
}

.metric-card {
    background: #111E2E;
    border: 1px solid rgba(148,168,186,.14);
    border-radius: 13px;
    padding: 18px;
    min-height: 115px;
}

.metric-icon {
    font-size: 19px;
    margin-bottom: 10px;
}

.metric-label {
    font-size: 10px;
    color: #94A8BA;
    font-weight: 750;
    letter-spacing: 1px;
}

.metric-value {
    font-size: 27px;
    color: #F5F7FA;
    font-weight: 800;
    margin-top: 7px;
}

.feature-card {
    background: #111E2E;
    border: 1px solid rgba(148,168,186,.14);
    border-radius: 13px;
    padding: 21px;
    min-height: 145px;
}

.feature-icon {
    font-size: 24px;
    margin-bottom: 12px;
}

.feature-title {
    color: #F5F7FA;
    font-size: 15px;
    font-weight: 750;
    margin-bottom: 8px;
}

.feature-description {
    color: #94A8BA;
    font-size: 12px;
    line-height: 1.7;
}

.section-title {
    font-size: 21px;
    color: #F5F7FA;
    font-weight: 800;
    letter-spacing: -.4px;
}

.section-description {
    color: #8298AB;
    font-size: 12px;
    margin-top: 5px;
    margin-bottom: 18px;
}

.stButton > button {
    background: #15263A;
    border: 1px solid rgba(148,168,186,.2);
    border-radius: 9px;
    color: #EAF2F8;
    font-size: 13px;
    font-weight: 650;
    min-height: 41px;
    transition: .2s ease;
}

.stButton > button:hover {
    background: rgba(34,211,197,.12);
    border-color: #22D3C5;
    color: #22D3C5;
}

.stButton > button[kind="primary"] {
    background: #22D3C5;
    border: 1px solid #22D3C5;
    color: #071A20;
    font-weight: 800;
}

.stButton > button[kind="primary"]:hover {
    background: #17BEB1;
    border-color: #17BEB1;
    color: #071A20;
}

.stTextInput input,
.stTextArea textarea,
.stChatInput textarea,
div[data-baseweb="select"] > div {
    background: #111E2E !important;
    color: #F5F7FA !important;
    border-color: rgba(148,168,186,.22) !important;
    border-radius: 9px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #22D3C5 !important;
    box-shadow: 0 0 0 1px #22D3C5 !important;
}

div[data-testid="stChatMessage"] {
    background: #111E2E;
    border: 1px solid rgba(148,168,186,.13);
    border-radius: 13px;
    padding: 14px;
    margin-bottom: 11px;
}

hr {
    border-color: rgba(148,168,186,.14);
}

.sidebar-model {
    background: #111E2E;
    border: 1px solid rgba(34,211,197,.2);
    border-radius: 10px;
    padding: 14px;
    margin-top: 15px;
}

.sidebar-model-label {
    color: #22D3C5;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1px;
}

.sidebar-model-name {
    color: #F5F7FA;
    font-size: 14px;
    font-weight: 750;
    margin-top: 8px;
}

.sidebar-model-info {
    color: #8298AB;
    font-size: 11px;
    margin-top: 5px;
}

.nova-footer {
    text-align: center;
    color: #657D91;
    font-size: 10px;
    letter-spacing: 1.4px;
    padding-top: 30px;
}

</style>
"""

st.html(dedent(CSS))


# =========================================================
# SESSION INITIALIZATION
# =========================================================

initialize_chat()


# =========================================================
# NAVIGATION FUNCTIONS
# =========================================================

def navigate_to(page):

    st.session_state.page = page

    st.session_state.sidebar_navigation = page

    st.session_state.top_navigation = page


def sidebar_changed():

    selected = st.session_state.sidebar_navigation

    navigate_to(selected)


def top_changed():

    selected = st.session_state.top_navigation

    navigate_to(selected)


def start_new_chat():

    new_chat()

    navigate_to("Workspace")


def queue_prompt(prompt):

    st.session_state.pending_prompt = prompt

    navigate_to("Workspace")


def open_saved_chat(conversation_id):

    load_conversation(conversation_id)

    navigate_to("Workspace")


def remove_saved_chat(conversation_id):

    delete_conversation(conversation_id)


def restore_generation_defaults():

    st.session_state.generation_max_tokens = MAX_NEW_TOKENS

    st.session_state.generation_temperature = TEMPERATURE

    st.session_state.generation_top_p = TOP_P


def submit_code_studio_request():

    language = st.session_state.get(
        "code_language",
        "Python"
    )

    task = st.session_state.get(
        "code_task",
        "Write code"
    )

    code_text = st.session_state.get(
        "code_input",
        ""
    )

    if not code_text.strip():

        st.session_state.code_form_error = (
            "Enter your code or requirements first."
        )

        return

    st.session_state.code_form_error = ""

    st.session_state.pending_prompt = f"""
Programming language: {language}

Task: {task}

Code or requirements:

{code_text}

Please provide a correct solution.
Explain the important parts clearly.
If debugging, identify the likely error and show corrected code.
"""

    navigate_to("Workspace")


def submit_knowledge_request():

    custom_topic = st.session_state.get(
        "custom_learning_topic",
        ""
    ).strip()

    if not custom_topic:

        st.session_state.knowledge_form_error = (
            "Enter a topic first."
        )

        return

    st.session_state.knowledge_form_error = ""

    st.session_state.pending_prompt = (
        f"Teach me {custom_topic} step by step, "
        "starting with the basics and including examples."
    )

    navigate_to("Workspace")


# =========================================================
# DISPLAY FUNCTIONS
# =========================================================

def render_html(content):

    st.html(dedent(content))


def section_title(title, description):

    render_html(f"""
    <div style="margin-top:22px;margin-bottom:18px;">

        <div class="section-title">
            {html.escape(title)}
        </div>

        <div class="section-description">
            {html.escape(description)}
        </div>

    </div>
    """)


def metric_card(icon, label, value):

    render_html(f"""
    <div class="metric-card">

        <div class="metric-icon">{icon}</div>

        <div class="metric-label">
            {html.escape(str(label))}
        </div>

        <div class="metric-value">
            {html.escape(str(value))}
        </div>

    </div>
    """)


def feature_card(icon, title, description):

    render_html(f"""
    <div class="feature-card">

        <div class="feature-icon">{icon}</div>

        <div class="feature-title">
            {html.escape(title)}
        </div>

        <div class="feature-description">
            {html.escape(description)}
        </div>

    </div>
    """)


# =========================================================
# MODEL LOADING
# =========================================================

@st.cache_resource(show_spinner=False)
def get_model():

    return load_chatbot_model()


# =========================================================
# RESPONSE GENERATION
# =========================================================

def run_prompt(prompt):

    if not prompt or not prompt.strip():
        return

    try:

        with st.spinner("Loading NOVA AI..."):

            tokenizer, model = get_model()

        st.session_state.nova_model_loaded = True

        add_message(
            "user",
            prompt.strip()
        )

        with st.spinner("NOVA is generating your response..."):

            answer = generate_response(
                tokenizer,
                model,
                st.session_state.messages,
                max_new_tokens=st.session_state.generation_max_tokens,
                temperature=st.session_state.generation_temperature,
                top_p=st.session_state.generation_top_p
            )

        add_message(
            "assistant",
            answer
        )

        save_current_conversation()

        st.session_state.total_requests += 1

    except Exception as exc:

        st.error("NOVA AI could not complete this request.")

        st.exception(exc)


# =========================================================
# CHAT INTERFACE
# =========================================================

def render_chat():

    if not st.session_state.messages:

        render_html("""
        <div class="feature-card" style="margin:12px 0 18px;">

            <div class="feature-title">
                Start a conversation with NOVA
            </div>

            <div class="feature-description">
                Ask a question, request code, explore a concept
                or get help debugging.
            </div>

        </div>
        """)

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    prompt = st.chat_input("Message NOVA AI...")

    if prompt:

        run_prompt(prompt)

        st.rerun()


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    render_html("""
    <div style="padding:8px 3px 25px;">

        <div class="brand">
            <span class="brand-symbol">✦</span> NOVA AI
        </div>

        <div class="brand-subtitle">
            INTELLIGENT WORKSPACE
        </div>

    </div>
    """)

    st.markdown("#### MENU")

    st.radio(
        "Sidebar navigation",
        PAGES,
        key="sidebar_navigation",
        on_change=sidebar_changed,
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("#### WORKSPACE")

    st.button(
        "＋ New conversation",
        key="sidebar_new_chat",
        use_container_width=True,
        on_click=start_new_chat
    )

    render_html("""
    <div class="sidebar-model">

        <div class="sidebar-model-label">
            ACTIVE MODEL
        </div>

        <div class="sidebar-model-name">
            Qwen 2.5
        </div>

        <div class="sidebar-model-info">
            0.5B Instruct · CPU
        </div>

    </div>
    """)

    st.divider()

    st.caption(
        f"Current chat: {len(st.session_state.messages)} messages"
    )

    st.caption(
        f"Saved chats: {len(st.session_state.conversations)}"
    )

    st.caption("NOVA AI · VERSION 1.0")


# =========================================================
# TOP NAVIGATION
# =========================================================

nav_col, status_col = st.columns([5, 1.4])

with nav_col:

    st.radio(
        "Top navigation",
        PAGES,
        key="top_navigation",
        horizontal=True,
        on_change=top_changed,
        label_visibility="collapsed"
    )

with status_col:

    render_html("""
    <div style="text-align:right;padding-top:8px;">

        <span class="status">
            ● WORKSPACE
        </span>

    </div>
    """)

st.divider()


# =========================================================
# PROCESS PROMPTS FROM OTHER PAGES
# =========================================================

if (
    st.session_state.page == "Workspace"
    and st.session_state.pending_prompt
):

    queued_prompt = st.session_state.pending_prompt

    st.session_state.pending_prompt = None

    run_prompt(queued_prompt)

    st.rerun()


# =========================================================
# WORKSPACE PAGE
# =========================================================

if st.session_state.page == "Workspace":

    render_html("""
    <div class="hero">

        <div class="hero-label">
            ✦ YOUR AI WORKSPACE
        </div>

        <div class="hero-title">
            Work smarter.<br>
            Build with <span class="hero-accent">NOVA AI.</span>
        </div>

        <div class="hero-description">
            One intelligent workspace for learning,
            programming, problem-solving and creative work.
        </div>

    </div>
    """)

    col1, col2, col3 = st.columns(3)

    with col1:

        metric_card(
            "✦",
            "CURRENT CHAT MESSAGES",
            len(st.session_state.messages)
        )

    with col2:

        metric_card(
            "◈",
            "SAVED CONVERSATIONS",
            len(st.session_state.conversations)
        )

    with col3:

        metric_card(
            "⚡",
            "SESSION REQUESTS",
            st.session_state.total_requests
        )

    section_title(
        "Your workspace",
        "Choose a tool to get started."
    )

    c1, c2, c3 = st.columns(3)

    with c1:

        feature_card(
            "✧",
            "AI Assistant",
            "Ask questions and explore ideas with your Qwen-powered assistant."
        )

        st.button(
            "Open AI Assistant →",
            key="go_assistant",
            use_container_width=True,
            on_click=navigate_to,
            args=("Workspace",)
        )

    with c2:

        feature_card(
            "⌘",
            "Code Studio",
            "Generate, explain, debug and improve code."
        )

        st.button(
            "Open Code Studio →",
            key="go_code",
            use_container_width=True,
            on_click=navigate_to,
            args=("Code Studio",)
        )

    with c3:

        feature_card(
            "◈",
            "Knowledge Hub",
            "Learn technical concepts through guided prompts."
        )

        st.button(
            "Explore Knowledge →",
            key="go_knowledge",
            use_container_width=True,
            on_click=navigate_to,
            args=("Knowledge Hub",)
        )

    section_title(
        "Quick prompts",
        "Start with one of these common tasks."
    )

    prompts = [
        "Explain machine learning with a simple example.",
        "Teach me Python functions step by step.",
        "Explain BERT and transformer architecture.",
        "Help me debug a Python program."
    ]

    p1, p2 = st.columns(2)

    for i, prompt_text in enumerate(prompts):

        with (p1 if i % 2 == 0 else p2):

            st.button(
                prompt_text,
                key=f"quick_prompt_{i}",
                use_container_width=True,
                on_click=queue_prompt,
                args=(prompt_text,)
            )

    section_title(
        "AI Conversation",
        "Chat directly with your Qwen-powered assistant."
    )

    render_chat()


# =========================================================
# CODE STUDIO PAGE
# =========================================================

elif st.session_state.page == "Code Studio":

    section_title(
        "⌘ Code Studio",
        "Your dedicated programming workspace."
    )

    left, right = st.columns(2)

    with left:

        feature_card(
            "⌨",
            "Build and generate",
            "Turn requirements into understandable code."
        )

    with right:

        feature_card(
            "⚙",
            "Debug and explain",
            "Understand errors and improve existing code."
        )

    st.markdown("### Create a programming request")

    with st.form("code_studio_form"):

        st.selectbox(
            "Programming language",
            [
                "Python",
                "C++",
                "Java",
                "JavaScript",
                "SQL"
            ],
            key="code_language"
        )

        st.selectbox(
            "What should NOVA do?",
            [
                "Write code",
                "Explain code",
                "Debug code",
                "Optimize code",
                "Create a project"
            ],
            key="code_task"
        )

        st.text_area(
            "Code or requirements",
            height=220,
            placeholder="Example: Write a Python program to add two numbers.",
            key="code_input"
        )

        st.form_submit_button(
            "Generate with NOVA →",
            type="primary",
            use_container_width=True,
            on_click=submit_code_studio_request
        )

    if st.session_state.get("code_form_error"):

        st.warning(
            st.session_state.code_form_error
        )


# =========================================================
# KNOWLEDGE HUB PAGE
# =========================================================

elif st.session_state.page == "Knowledge Hub":

    section_title(
        "◈ Knowledge Hub",
        "Choose a topic and ask NOVA to teach you."
    )

    topics = [
        (
            "Machine Learning",
            "Algorithms, datasets, model training and evaluation."
        ),
        (
            "Deep Learning",
            "Neural networks, CNNs, RNNs and transformers."
        ),
        (
            "Natural Language Processing",
            "Tokenization, embeddings, BERT and GPT."
        ),
        (
            "Data Structures",
            "Arrays, linked lists, stacks, queues, trees and graphs."
        ),
        (
            "Computer Vision",
            "Image processing, feature extraction and CNNs."
        ),
        (
            "Python Programming",
            "Python fundamentals, OOP, libraries and projects."
        )
    ]

    for start in range(0, len(topics), 2):

        col_a, col_b = st.columns(2)

        for col, topic in zip(
            [col_a, col_b],
            topics[start:start + 2]
        ):

            with col:

                feature_card(
                    "✧",
                    topic[0],
                    topic[1]
                )

                st.button(
                    f"Learn {topic[0]} →",
                    key=f"learn_{start}_{topic[0]}",
                    use_container_width=True,
                    on_click=queue_prompt,
                    args=(
                        f"Teach me {topic[0]} from beginner level. "
                        "Use a clear learning order, examples "
                        "and small practice tasks.",
                    )
                )

    section_title(
        "Ask about another topic",
        "Enter any subject you want to learn."
    )

    with st.form("knowledge_form"):

        st.text_input(
            "Learning topic",
            placeholder="Example: Explain self-attention in transformers",
            key="custom_learning_topic"
        )

        st.form_submit_button(
            "Learn with NOVA →",
            type="primary",
            use_container_width=True,
            on_click=submit_knowledge_request
        )

    if st.session_state.get("knowledge_form_error"):

        st.warning(
            st.session_state.knowledge_form_error
        )


# =========================================================
# HISTORY PAGE
# =========================================================

elif st.session_state.page == "History":

    section_title(
        "◷ Conversation History",
        "Open, export or delete conversations saved on this computer."
    )

    st.button(
        "＋ Start a new conversation",
        type="primary",
        on_click=start_new_chat
    )

    conversations = st.session_state.conversations

    if not conversations:

        st.info(
            "No saved conversations yet. "
            "Start chatting with NOVA AI to create your first history item."
        )

    else:

        for conversation in conversations:

            with st.container(border=True):

                st.markdown(
                    f"**{conversation.get('title', 'Untitled conversation')}**"
                )

                st.caption(
                    f"Last updated: {conversation.get('updated', 'Unknown')}"
                )

                messages = conversation.get(
                    "messages",
                    []
                )

                preview = next(
                    (
                        message.get("content", "")
                        for message in messages
                        if message.get("role") == "user"
                    ),
                    ""
                )

                if preview:

                    st.write(
                        preview[:180]
                        + ("..." if len(preview) > 180 else "")
                    )

                export_content = "\n\n".join(
                    (
                        f"{message.get('role', 'unknown').upper()}:\n"
                        f"{message.get('content', '')}"
                    )
                    for message in messages
                )

                x1, x2, x3 = st.columns([2, 1, 1])

                with x1:

                    st.button(
                        "Open conversation",
                        key=f"open_{conversation['id']}",
                        use_container_width=True,
                        on_click=open_saved_chat,
                        args=(conversation["id"],)
                    )

                with x2:

                    st.download_button(
                        "Export TXT",
                        data=export_content,
                        file_name="nova_conversation.txt",
                        mime="text/plain",
                        key=f"export_{conversation['id']}",
                        use_container_width=True
                    )

                with x3:

                    st.button(
                        "Delete",
                        key=f"delete_{conversation['id']}",
                        use_container_width=True,
                        on_click=remove_saved_chat,
                        args=(conversation["id"],)
                    )


# =========================================================
# SETTINGS PAGE
# =========================================================

elif st.session_state.page == "Settings":

    section_title(
        "⚙ Settings",
        "Configure how NOVA AI generates responses."
    )

    st.markdown("### Model information")

    st.text_input(
        "Model name",
        value=MODEL_NAME,
        disabled=True
    )

    st.text_input(
        "Model framework",
        value="Hugging Face Transformers",
        disabled=True
    )

    st.text_input(
        "Execution device",
        value="CPU",
        disabled=True
    )

    st.divider()

    st.markdown("### Response generation")

    st.slider(
        "Maximum response tokens",
        min_value=64,
        max_value=512,
        step=16,
        key="generation_max_tokens"
    )

    st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        step=0.05,
        key="generation_temperature"
    )

    st.slider(
        "Top-p",
        min_value=0.1,
        max_value=1.0,
        step=0.05,
        key="generation_top_p"
    )

    st.caption(
        f"Input token limit: {MAX_INPUT_TOKENS} "
        f"· Conversation history pairs: {MAX_HISTORY}"
    )

    st.button(
        "Restore default generation settings",
        on_click=restore_generation_defaults
    )

    st.divider()

    st.markdown("### Conversation data")

    st.caption(
        "Conversation history is stored locally in "
        "data/conversations.json."
    )

    st.button(
        "Clear all saved conversations",
        type="primary",
        on_click=clear_all_history
    )

    st.divider()

    st.markdown("### About NOVA AI")

    st.write("NOVA AI · Intelligent Workspace")

    st.write(
        "Streamlit frontend · Qwen 2.5 0.5B Instruct · Python"
    )


# =========================================================
# FOOTER
# =========================================================

render_html("""
<div class="nova-footer">

    ✦ NOVA AI · INTELLIGENT WORKSPACE

    <br><br>

    POWERED BY QWEN 2.5 · BUILT WITH PYTHON

</div>
""")
