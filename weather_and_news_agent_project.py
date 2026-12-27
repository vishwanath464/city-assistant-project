import os
import requests
import streamlit as st
from dotenv import load_dotenv
from tavily import TavilyClient

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.tools import tool
from langchain_core.messages import ToolMessage
from langchain.agents import create_agent
from langchain.agents.middleware import wrap_tool_call

load_dotenv()


# ---------------- CUSTOM EXCEPTION FOR UI APPROVAL ----------------
class ToolApprovalRequired(Exception):
    """Pauses agent execution so Streamlit can ask the user for approval."""
    def __init__(self, tool_name: str, tool_args: dict):
        self.tool_name = tool_name
        self.tool_args = tool_args


# ---------------- TOOLS ----------------
@tool
def get_weather(city: str) -> str:
    """Get current weather of a city."""
    # Checks both your original spelling and the standard spelling
    api_key = os.getenv("OPENWARHER_API_KEY") or os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        return "error: OPENWEATHER_API_KEY is not set in environment variables"

    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    response = requests.get(url)
    data = response.json()

    if str(data.get("cod")) != "200":
        return f"error: {data.get('message', 'could not fetch weather')}"

    temp = data["main"]["temp"]
    desc = data["weather"][0]["description"]
    return f"Weather in {city}: {desc}, {temp}°C"


@tool
def get_news(city: str) -> str:
    """Get the latest news headlines for a given city."""
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return "error: TAVILY_API_KEY is not set in environment variables"

    tavily_client = TavilyClient(api_key=api_key)
    try:
        response = tavily_client.search(
            query=f"latest news in {city} in english",
            topic="news",
            search_depth="basic",
            max_results=5,
            time_range="week",
        )
    except Exception as e:
        return f"error fetching news: {e}"

    results = response.get("results", [])
    if not results:
        return f"No recent news found for {city}."

    formatted_news = []
    for i, item in enumerate(results, 1):
        title = item.get("title", "No title")
        content = item.get("content", "").strip()
        url = item.get("url", "")
        formatted_news.append(f"{i}. {title}\n   {content}\n   Source: {url}")

    return f"Latest news in {city}:\n\n" + "\n\n".join(formatted_news)


# ---------------- AGENT & MIDDLEWARE SETUP ----------------
@st.cache_resource
def get_llm():
    return ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")


def get_agent(decisions: dict):
    @wrap_tool_call
    def log_and_handle_tool_call(request, handler):
        tool_name = request.tool_call["name"]
        tool_args = request.tool_call["args"]
        tool_call_id = request.tool_call["id"]

        call_key = f"{tool_name}:{tool_args}"

        if call_key not in decisions:
            raise ToolApprovalRequired(tool_name, tool_args)

        if decisions[call_key] == "no":
            return ToolMessage(
                content=f"Tool call to {tool_name} was denied by the user.",
                tool_call_id=tool_call_id,
            )

        return handler(request)

    return create_agent(
        get_llm(),
        tools=[get_weather, get_news],
        middleware=[log_and_handle_tool_call],
        system_prompt="You are a helpful city assistant.",
    )


def extract_text(content) -> str:
    """Safely extracts text whether Gemini returns a string or content blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        texts = [
            item["text"]
            for item in content
            if isinstance(item, dict) and "text" in item
        ]
        if texts:
            return "\n".join(texts)
    return str(content)


def run_agent():
    """Runs the agent with the current chat history and handles approval pauses."""
    agent = get_agent(dict(st.session_state.tool_decisions))
    try:
        with st.spinner("Thinking..."):
            result = agent.invoke({"messages": st.session_state.messages})
        reply = extract_text(result["messages"][-1].content)
        st.session_state.messages.append({"role": "assistant", "content": reply})
        st.session_state.pending_approval = None
        st.session_state.tool_decisions = {}
        st.rerun()
    except ToolApprovalRequired as e:
        st.session_state.pending_approval = {
            "tool_name": e.tool_name,
            "tool_args": e.tool_args,
        }
        st.rerun()


# ---------------- STREAMLIT UI ----------------
st.set_page_config(page_title="City Assistant", page_icon="🌆")
st.title("🌆 City Assistant")
st.caption("Ask for the latest weather or news in any city.")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "pending_approval" not in st.session_state:
    st.session_state.pending_approval = None
if "tool_decisions" not in st.session_state:
    st.session_state.tool_decisions = {}

# Sidebar controls
with st.sidebar:
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.pending_approval = None
        st.session_state.tool_decisions = {}
        st.rerun()

# Render chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Show Approve / Deny UI if a tool call is waiting
if st.session_state.pending_approval:
    pending = st.session_state.pending_approval
    tool_name = pending["tool_name"]
    tool_args = pending["tool_args"]
    call_key = f"{tool_name}:{tool_args}"

    st.warning(f"Agent wants to call **{tool_name}** with `{tool_args}`. Approve?")
    col1, col2 = st.columns(2)

    with col1:
        if st.button("✅ Approve", use_container_width=True):
            st.session_state.tool_decisions[call_key] = "yes"
            st.session_state.pending_approval = None
            run_agent()

    with col2:
        if st.button("❌ Deny", use_container_width=True):
            st.session_state.tool_decisions[call_key] = "no"
            st.session_state.pending_approval = None
            run_agent()

# Chat input (disabled while waiting for approval)
if prompt := st.chat_input(
    "Ask about weather or news in a city...",
    disabled=st.session_state.pending_approval is not None,
):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    run_agent()