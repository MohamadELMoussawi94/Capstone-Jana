import os

import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, AIMessageChunk
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent

from tools import get_table_of_contents_text, read_section
from logger import get_logger


def run():

    log = get_logger("app")

    # ── Env ───────────────────────────────────────────────────────────────────
    load_dotenv()
    os.environ.setdefault("GOOGLE_API_KEY", os.getenv("GOOGLE_API_KEY", ""))
    log.info("Environment loaded — API key %s", "SET" if os.getenv("GOOGLE_API_KEY") else "MISSING")

    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
 
        html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
 
        /* Main background */
        .stApp {
            background-color: #212121;
        }
 
        /* Sidebar */
        section[data-testid="stSidebar"] {
            background-color: #171717;
            border-right: 1px solid #2f2f2f;
        }
        section[data-testid="stSidebar"] * {
            color: #ececec;
        }
 
        /* Header */
        .app-header {
            text-align: center;
            padding: 2rem 0 1rem;
        }
        .app-header h1 {
            font-size: 1.6rem;
            font-weight: 600;
            color: #ececec;
            margin: 0;
        }
        .app-header p {
            color: #9a9a9a;
            font-size: 0.85rem;
            margin-top: 0.4rem;
        }
 
        /* Chat bubbles */
        [data-testid="stChatMessage"] {
            background: #2f2f2f !important;
            border: 1px solid #3a3a3a !important;
            border-radius: 12px !important;
            margin-bottom: 0.6rem;
            color: #ececec;
        }
 
        /* White text inside chat messages — scoped to stChatMessageContent only, not sidebar */
        [data-testid="stChatMessageContent"] p,
        [data-testid="stChatMessageContent"] li,
        [data-testid="stChatMessageContent"] h1,
        [data-testid="stChatMessageContent"] h2,
        [data-testid="stChatMessageContent"] h3,
        [data-testid="stChatMessageContent"] code,
        [data-testid="stChatMessageContent"] strong,
        [data-testid="stChatMessageContent"] em {
            color: #ececec !important;
        }
 
        /* Tool status block */
        [data-testid="stStatus"] {
            background: #2a2a2a !important;
            border: 1px solid #3a3a3a !important;
            border-radius: 8px !important;
        }
 
        /* Chat input */
        [data-testid="stChatInput"] textarea {
            background: #2f2f2f !important;
            border: 1px solid #4a4a4a !important;
            border-radius: 12px !important;
            color: #ececec !important;
        }
        [data-testid="stChatInput"] textarea::placeholder {
            color: #8e8e8e !important;
        }
 
        /* Bottom bar container */
        [data-testid="stBottom"] {
            background-color: #212121 !important;
        }
        [data-testid="stBottom"] > div {
            background-color: #212121 !important;
        }
        [data-testid="stBottomBlockContainer"] {
            background-color: #212121 !important;
        }
 
        /* Chat input wrapper & inner elements */
        .stChatInput,
        [data-testid="stChatInput"] > div {
            background-color: #2f2f2f !important;
            border-color: #4a4a4a !important;
            border-radius: 12px !important;
        }
        [data-testid="stChatInput"] [data-baseweb="textarea"],
        [data-testid="stChatInput"] [data-baseweb="base-input"] {
            background-color: #2f2f2f !important;
            border-color: #4a4a4a !important;
        }
 
        /* Submit button */
        [data-testid="stChatInputSubmitButton"] {
            background-color: transparent !important;
            color: #ececec !important;
        }
        [data-testid="stChatInputSubmitButton"]:hover {
            color: #ffffff !important;
        }
 
        # /* Selectbox & text input */
        # .stSelectbox > div > div,
        # .stTextInput > div > div > input {
        #     background-color: #2f2f2f !important;
        #     color: #ececec !important;
        #     border-color: #4a4a4a !important;
        # }
 
        /* Top header bar */
        [data-testid="stHeader"],
        .stAppHeader {
            background-color: #212121 !important;
            color: #ececec !important;
        }
        [data-testid="stToolbar"],
        .stAppToolbar {
            background-color: #212121 !important;
        }
        [data-testid="stToolbar"] button,
        [data-testid="stMainMenuButton"],
        [data-testid="stAppDeployButton"] button {
            color: #9a9a9a !important;
        }
        [data-testid="stToolbar"] button:hover,
        [data-testid="stMainMenuButton"]:hover,
        [data-testid="stAppDeployButton"] button:hover {
            color: #ececec !important;
        }
 
        /* Scrollbar */
        ::-webkit-scrollbar { width: 5px; }
        ::-webkit-scrollbar-track { background: transparent; }
        ::-webkit-scrollbar-thumb { background: #4a4a4a; border-radius: 10px; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # ── Header ─────────────────────────────────────────────────────────────────
    st.markdown(
        """
        <div class="app-header">
            <h1>📄 Capstone Report Q&A</h1>
            <p>Ask anything about Jana's MSBA Capstone Report — powered by Gemini & LangGraph</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Build agent (cached per session) ───────────────────────────────────────
    _TOC = get_table_of_contents_text()
    log.info("Injected TOC into system prompt (%d sections)", _TOC.count("\n") + 1)

    SYSTEM_PROMPT = (
        "You are a friendly and knowledgeable research assistant. "
        "You can answer general questions using your own knowledge. "
        "You also have access to a tool called 'read_section' that reads a specific section from a capstone report. "
        "Only use the tool when the user's question is specifically about the report or its content. "
        "If you looked in the report and the answer isn't there, say so honestly.\n\n"
        "Here is the report's table of contents — use the exact section titles when calling read_section:\n"
        f"{_TOC}"
    )

    # Models sourced from https://ai.google.dev/gemini-api/docs/models (May 2026)
    AVAILABLE_MODELS = {
        "Gemini 2.5 Flash":          "gemini-2.5-flash",
        "Gemini 2.5 Flash-Lite":     "gemini-2.5-flash-lite",
       # "Gemini 2.5 Pro":            "gemini-2.5-pro",
        "Gemini 3 Flash (Preview)":  "gemini-3-flash-preview",
        #"Gemini 3.1 Pro (Preview)":  "gemini-3.1-pro-preview",
       # "Gemini 3.1 Flash-Lite (Preview)": "gemini-3.1-flash-lite-preview",
    }

    # ── Sidebar: settings ──────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown("### ⚙️ Settings")

        # Model selector
        selected_label = st.selectbox(
            "Model",
            options=list(AVAILABLE_MODELS.keys()),
            index=0,
            help="Select the Gemini model to use for answering questions.",
        )
        selected_model = AVAILABLE_MODELS[selected_label]
        st.caption(f"`{selected_model}`")

        # API key — user override (empty by default, .env is a silent fallback)
        env_key = os.getenv("GOOGLE_API_KEY", "")
        user_key = st.text_input(
            "Google API Key (optional)",
            value="",
            type="password",
            placeholder="Paste your own key to override",
            help="Leave blank to use the default key from .env. Paste your own to override.",
        )

        if user_key.strip():
            active_key = user_key.strip()
            st.caption("🔑 Using **your** API key")
        elif env_key:
            active_key = env_key
            st.caption("🔑 Using default key from `.env`")
        else:
            active_key = ""
            st.warning("⚠️ No API key. Add one above or in `.env`.")

        os.environ["GOOGLE_API_KEY"] = active_key

    @st.cache_resource
    def build_agent(model_id: str, api_key: str):
        log.info("Building LangGraph agent with model=%s", model_id)
        llm = ChatGoogleGenerativeAI(
            model=model_id,
            temperature=0.2,
            streaming=True,
            google_api_key=api_key,
        )
        tools = [read_section]

        agent = create_agent(
            model=llm,
            tools=tools,
        )
        agent.stream_mode = ["messages", "updates"]
        log.info("Agent built — model=%s, tools=%s", model_id, [t.name for t in tools])
        return agent

    agent = build_agent(selected_model, active_key)

    # ── Session state ──────────────────────────────────────────────────────────
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "lc_messages" not in st.session_state:
        st.session_state.lc_messages = []

    # ── Render history ─────────────────────────────────────────────────────────
    for msg in st.session_state.messages:
        if msg["role"] == "tool":
            with st.chat_message("assistant"):
                with st.expander(f"🔧 {msg['tool_name']}", expanded=False):
                    st.code(msg["content"][:500], language="text")
        else:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    # ── Handle new input ───────────────────────────────────────────────────────
    if prompt := st.chat_input("Ask a question about the report…"):

        log.info("User prompt: %s", prompt[:80])

        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.lc_messages.append(HumanMessage(content=prompt))

        with st.chat_message("assistant"):
            response_placeholder = st.empty()

            def run_agent() -> str:
                accumulated_text = ""
                active_statuses = {}

                input_payload = {
                    "messages": [
                        ("system", SYSTEM_PROMPT),
                        *st.session_state.lc_messages,
                    ],
                }

                log.info("Streaming agent with %d message(s)…", len(st.session_state.lc_messages))

                for chunk in agent.stream(input_payload):
                    stream_type, data = chunk

                    if stream_type == "messages":
                        message, metadata = data

                        if isinstance(message, AIMessageChunk):
                            if isinstance(message.content, str) and message.content:
                                accumulated_text += message.content
                                response_placeholder.markdown(accumulated_text + "▌")

                            if message.tool_call_chunks:
                                for tc in message.tool_call_chunks:
                                    tc_id = tc.get("id")
                                    tc_name = tc.get("name")
                                    if tc_id and tc_name and tc_id not in active_statuses:
                                        log.info("Tool call requested: %s (id=%s)", tc_name, tc_id[:8])
                                        status_ctx = st.status(f"🔧 Calling **{tc_name}**…", expanded=True)
                                        status_ctx.__enter__()
                                        if tc_name == "get_table_of_contents":
                                            st.write("📑 Fetching table of contents…")
                                        elif tc_name == "read_section":
                                            st.write(f"📖 Reading section…")
                                        active_statuses[tc_id] = {"ctx": status_ctx, "name": tc_name}

                    elif stream_type == "updates":
                        if "tools" in data:
                            tool_messages = data["tools"].get("messages", [])
                            for tool_msg in tool_messages:
                                tc_id = getattr(tool_msg, "tool_call_id", None)
                                tool_name = getattr(tool_msg, "name", "tool")
                                result_text = str(getattr(tool_msg, "content", ""))

                                log.info("Tool result: %s → %d chars", tool_name, len(result_text))
                                log.debug("Tool result preview: %s", result_text[:120])

                                if tc_id and tc_id in active_statuses:
                                    info = active_statuses.pop(tc_id)
                                    preview = result_text[:400] + ("…" if len(result_text) > 400 else "")
                                    st.markdown(
                                        f"<details><summary>📋 Result preview</summary>"
                                        f"<pre style='font-size:0.75rem;white-space:pre-wrap;'>{preview}</pre>"
                                        f"</details>",
                                        unsafe_allow_html=True,
                                    )
                                    info["ctx"].update(
                                        label=f"✅ **{info['name']}** complete",
                                        state="complete",
                                        expanded=False,
                                    )
                                    info["ctx"].__exit__(None, None, None)

                                st.session_state.messages.append({
                                    "role": "tool",
                                    "tool_name": tool_name,
                                    "content": result_text,
                                })

                for tc_id, info in active_statuses.items():
                    log.warning("Orphaned status block: %s (id=%s)", info["name"], tc_id[:8])
                    info["ctx"].update(label=f"⚠️ **{info['name']}**", state="error", expanded=False)
                    info["ctx"].__exit__(None, None, None)

                log.info("Response complete — %d chars total", len(accumulated_text))
                return accumulated_text

            full_response = run_agent()
            response_placeholder.markdown(full_response or "_No response generated._")

        st.session_state.messages.append({"role": "assistant", "content": full_response})
        st.session_state.lc_messages.append(AIMessage(content=full_response))
