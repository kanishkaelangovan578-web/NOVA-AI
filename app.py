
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
    initial_sidebar_state="collapsed"
)

PAGES = [
    "Workspace",
    "Code Studio",
    "Knowledge Hub",
    "History",
    "Settings"
]


# =========================================================
# SESSION INITIALIZATION
# =========================================================

initialize_chat()

defaults = {
    "page": "Workspace",
    "pending_prompt": None,
    "total_requests": 0,
    "generation_max_tokens": MAX_NEW_TOKENS,
    "generation_temperature": TEMPERATURE,
    "generation_top_p": TOP_P,
    "code_form_error": "",
    "knowledge_form_error": "",
    "nova_model_loaded": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# NAVIGATION FUNCTIONS
# =========================================================

def navigate_to(page):
    st.session_state.page = page


def start_new_chat():
    new_chat()
    st.session_state.page = "Workspace"


def queue_prompt(prompt):
    st.session_state.pending_prompt = prompt
    st.session_state.page = "Workspace"


def open_saved_chat(conversation_id):
    load_conversation(conversation_id)
    st.session_state.page = "Workspace"


def remove_saved_chat(conversation_id):
    delete_conversation(conversation_id)


def restore_generation_defaults():
    st.session_state.generation_max_tokens = MAX_NEW_TOKENS
    st.session_state.generation_temperature = TEMPERATURE
    st.session_state.generation_top_p = TOP_P


# =========================================================
# FORM CALLBACKS
# =========================================================

def submit_code_studio_request():

    language = st.session_state.get("code_language", "Python")
    task = st.session_state.get("code_task", "Write code")
    code_text = st.session_state.get("code_input", "")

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

    st.session_state.page = "Workspace"


def submit_knowledge_request():

    custom_topic = st.session_state.get(
        "custom_learning_topic", ""
    ).strip()

    if not custom_topic:
        st.session_state.knowledge_form_error = "Enter a topic first."
        return

    st.session_state.knowledge_form_error = ""

    st.session_state.pending_prompt = (
        f"Teach me {custom_topic} step by step, "
        "starting with the basics and including examples."
    )

    st.session_state.page = "Workspace"


# =========================================================
# NOVA AI PROFESSIONAL DESIGN
# NAVY + ELECTRIC TEAL ONLY
# =========================================================

CSS = """
<style>

:root {
    --nova-bg: #0B1220;
    --nova-panel: #111E2E;
    --nova-card: #15263A;
    --nova-teal: #22D3C5;
    --nova-white: #F5F7FA;
    --nova-muted: #94A8BA;
}

/* MAIN APPLICATION */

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

/* NAVIGATION BUTTONS */

.stButton button {
    cursor: pointer;
    background: var(--nova-card);
    border: 1px solid rgba(148,168,186,0.2);
    border-radius: 9px;
    color: var(--nova-white);
    font-size: 13px;
    font-weight: 650;
    min-height: 41px;
}

.stButton button[kind="primary"] {
    background: var(--nova-teal);
    border: 1px solid var(--nova-teal);
    color: #071A20;
    font-weight: 800;
}

.stButton button:hover {
    background: rgba(34,211,197,0.12);
    border-color: var(--nova-teal);
    color: var(--nova-teal);
}

/* HERO SECTION */

.hero {
    padding: 25px 0 12px;
}

.hero-label {
    color: var(--nova-teal);
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
}

.hero-title {
    font-size: clamp(34px,4vw,49px);
    line-height: 1.12;
    font-weight: 850;
    letter-spacing: -1.8px;
    color: var(--nova-white);
    margin-top: 15px;
}

.hero-accent {
    color: var(--nova-teal);
}

.hero-description {
    color: var(--nova-muted);
    font-size: 14px;
    line-height: 1.8;
    max-width: 690px;
    margin-top: 13px;
}

/* NOVA BIO CARD */

.bio-card {
    background: rgba(34,211,197,0.08);
    border: 1px solid rgba(34,211,197,0.24);
    border-radius: 15px;
    padding: 23px;
    margin: 15px 0 22px;
}

.bio-label {
    color: var(--nova-teal);
    font-size: 10px;
    font-weight: 850;
    letter-spacing: 2px;
}

.bio-heading {
    color: var(--nova-white);
    font-size: 21px;
    font-weight: 800;
    margin-top: 10px;
}

.bio-description {
    color: #B0C0CE;
    font-size: 13px;
    line-height: 1.9;
    margin-top: 9px;
}

.bio-tagline {
    color: var(--nova-teal);
    font-size: 12px;
    font-weight: 750;
    margin-top: 13px;
}

/* METRIC CARDS */

.metric-card {
    background: var(--nova-panel);
    border: 1px solid rgba(148,168,186,0.14);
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
    color: var(--nova-muted);
    font-weight: 750;
    letter-spacing: 1px;
}

.metric-value {
    font-size: 27px;
    color: var(--nova-white);
    font-weight: 800;
    margin-top: 7px;
}

/* FEATURE CARDS */

.feature-card {
    background: var(--nova-panel);
    border: 1px solid rgba(148,168,186,0.14);
    border-radius: 13px;
    padding: 21px;
    min-height: 145px;
}

.feature-icon {
    font-size: 24px;
    margin-bottom: 12px;
    color: var(--nova-teal);
}

.feature-title {
    color: var(--nova-white);
    font-size: 15px;
    font-weight: 750;
    margin-bottom: 8px;
}

.feature-description {
    color: var(--nova-muted);
    font-size: 12px;
    line-height: 1.7;
}

/* SECTION HEADINGS */

.section-title {
    font-size: 21px;
    color: var(--nova-white);
    font-weight: 800;
    letter-spacing: -0.4px;
}

.section-description {
    color: #8298AB;
    font-size: 12px;
    margin-top: 5px;
    margin-bottom: 18px;
}

/* CHAT MESSAGES */

div[data-testid="stChatMessage"] {
    background: var(--nova-panel);
    border: 1px solid rgba(148,168,186,0.13);
    border-radius: 13px;
    padding: 14px;
    margin-bottom: 11px;
}

/* FOOTER */

.nova-footer {
    text-align: center;
    color: #8298AB;
    font-size: 10px;
    letter-spacing: 1.4px;
    padding-top: 30px;
}

/* DIVIDERS */

hr {
    border-color: rgba(148,168,186,0.14);
}

</style>
"""

st.markdown(
    dedent(CSS),
    unsafe_allow_html=True
)


# =========================================================
# DISPLAY HELPERS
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


def render_bio():

    render_html("""
    <div class="bio-card">

        <div class="bio-label">
            INTRODUCING NOVA AI
        </div>

        <div class="bio-heading">
            Your Intelligent AI Assistant
        </div>

        <div class="bio-description">
            NOVA AI is an AI-powered assistant designed to make
            learning, exploring, programming and problem-solving
            easier. Powered by Qwen 2.5, it helps you explore ideas,
            understand technical concepts, generate code and get
            assistance with everyday questions through one
            intelligent workspace.
        </div>

        <div class="bio-tagline">
            Think Smarter. Explore Further. Powered by NOVA AI.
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

        add_message("user", prompt.strip())

        with st.spinner("NOVA is generating your response..."):

            answer = generate_response(
                tokenizer,
                model,
                st.session_state.messages,
                max_new_tokens=st.session_state.generation_max_tokens,
                temperature=st.session_state.generation_temperature,
                top_p=st.session_state.generation_top_p
            )

        add_message("assistant", answer)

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
# TOP NAVIGATION
# =========================================================

nav_columns = st.columns(5)

for index, page_name in enumerate(PAGES):

    with nav_columns[index]:

        if st.button(
            page_name,
            key=f"nova_nav_{index}",
            use_container_width=True,
            type=(
                "primary"
                if st.session_state.page == page_name
                else "secondary"
            )
        ):

            st.session_state.page = page_name
            st.rerun()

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

    render_bio()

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
            ["Python", "C++", "Java", "JavaScript", "SQL"],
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

    if st.session_state.code_form_error:
        st.warning(st.session_state.code_form_error)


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

    if st.session_state.knowledge_form_error:
        st.warning(st.session_state.knowledge_form_error)


# =========================================================
# HISTORY PAGE
# =========================================================

elif st.session_state.page == "History":

    section_title(
        "◷ Conversation History",
        "Open, export or delete conversations saved by this application."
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

                messages = conversation.get("messages", [])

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
        "Conversation history is stored by the application. "
        "On Streamlit Community Cloud, local file storage may not persist."
    )

    st.button(
        "Clear all saved conversations",
        type="primary",
        on_click=clear_all_history
    )

    st.divider()

    st.markdown("### ✦ About NOVA AI")

    render_bio()

    st.markdown("**Technology stack**")

    st.write(
        "Python · Streamlit · Hugging Face Transformers · Qwen 2.5"
    )

    st.caption(
        "NOVA AI · Intelligent Workspace · Version 1.0"
    )


# =========================================================
# FOOTER
# =========================================================

render_html("""
<div class="nova-footer">

    ✦ NOVA AI · INTELLIGENT WORKSPACE

    <br><br>

    THINK SMARTER · EXPLORE FURTHER

    <br><br>

    POWERED BY QWEN 2.5 · BUILT WITH PYTHON

</div>
""")
