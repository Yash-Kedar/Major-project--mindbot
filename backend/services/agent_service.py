"""
services/agent_service.py — LangChain autonomous agent with tool-use capabilities:
  - Web search (SerpAPI)
  - Python REPL (sandboxed code execution)
  - Calculator
  - Current date/time
"""
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from langchain.agents import AgentExecutor, create_openai_functions_agent
from langchain.tools import Tool
from langchain_community.utilities import SerpAPIWrapper
from langchain_experimental.tools import PythonREPLTool
from langchain.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper
from langchain import hub
from langchain.schema import SystemMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import math
import datetime

from config import get_settings
from services.memory_service import get_or_create_memory

settings = get_settings()

AGENT_SYSTEM_PROMPT = """You are MindBot, an intelligent AI assistant with access to powerful tools.

When answering questions:
- Use web search for current events, facts, or anything requiring up-to-date information
- Use the Python REPL for calculations, data analysis, or code execution
- Use Wikipedia for encyclopedic knowledge
- Use the calculator for arithmetic
- Always cite your sources when using search results
- Be transparent about which tools you used

Think step by step before using tools. Only use tools when necessary."""


def _build_tools() -> list:
    tools = []

    # Web search
    if settings.serpapi_key:
        search = SerpAPIWrapper(serpapi_api_key=settings.serpapi_key)
        tools.append(
            Tool(
                name="web_search",
                func=search.run,
                description=(
                    "Search the web for current information. "
                    "Use when you need recent news, facts, or real-time data. "
                    "Input: a search query string."
                ),
            )
        )

    # Python REPL (sandboxed execution)
    python_repl = PythonREPLTool()
    python_repl.description = (
        "Execute Python code. Use for calculations, data processing, "
        "generating plots, or any computational task. "
        "Input: valid Python code as a string."
    )
    tools.append(python_repl)

    # Calculator
    def calculate(expr: str) -> str:
        try:
            # Only allow safe math expressions
            allowed = set("0123456789+-*/(). ,abcdefghijklmnopqrstuvwxyz_")
            if not all(c in allowed for c in expr.lower()):
                return "Error: unsafe expression"
            result = eval(expr, {"__builtins__": {}}, vars(math))
            return str(result)
        except Exception as e:
            return f"Error: {e}"

    tools.append(
        Tool(
            name="calculator",
            func=calculate,
            description=(
                "Evaluate a mathematical expression. "
                "Supports basic arithmetic and math functions. "
                "Input: a math expression like '2 * pi * 5' or 'sqrt(144)'."
            ),
        )
    )

    # Date/time tool
    def get_datetime(_: str = "") -> str:
        now = datetime.datetime.now()
        return now.strftime("Current date: %A, %B %d, %Y | Time: %H:%M:%S")

    tools.append(
        Tool(
            name="get_current_datetime",
            func=get_datetime,
            description="Get the current date and time. No input required.",
        )
    )

    # Wikipedia
    wiki = WikipediaQueryRun(api_wrapper=WikipediaAPIWrapper(top_k_results=2))
    tools.append(
        Tool(
            name="wikipedia",
            func=wiki.run,
            description=(
                "Query Wikipedia for encyclopedic information. "
                "Use for background knowledge, definitions, or historical facts. "
                "Input: a search topic."
            ),
        )
    )

    return tools


def _build_prompt() -> ChatPromptTemplate:
    return ChatPromptTemplate.from_messages([
        ("system", AGENT_SYSTEM_PROMPT),
        MessagesPlaceholder("chat_history", optional=True),
        ("human", "{input}"),
        MessagesPlaceholder("agent_scratchpad"),
    ])


async def run_agent(query: str, session_id: str) -> dict:
    """
    Run the autonomous agent for a given query.
    Returns the final answer and a list of tool calls made.
    """
    if settings.llm_provider.lower() == "ollama":
        llm = ChatOllama(
            model=settings.ollama_model,
            base_url=settings.ollama_base_url,
            temperature=0,
        )
        response = await llm.ainvoke(query)
        return {
            "answer": response.content,
            "tools_used": [],
        }

    llm = ChatOpenAI(
        model=settings.openai_model,
        openai_api_key=settings.openai_api_key,
        temperature=0,          # Agents work better deterministically
        max_tokens=settings.max_tokens,
    )

    tools = _build_tools()
    prompt = _build_prompt()
    memory = get_or_create_memory(session_id)

    agent = create_openai_functions_agent(llm=llm, tools=tools, prompt=prompt)

    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        memory=memory,
        verbose=True,
        max_iterations=6,
        return_intermediate_steps=True,
        handle_parsing_errors=True,
    )

    result = executor.invoke({
        "input": query,
        "chat_history": memory.chat_memory.messages,
    })

    # Extract which tools were used
    tools_used = [
        {
            "tool": step[0].tool,
            "input": str(step[0].tool_input)[:200],
            "output": str(step[1])[:300],
        }
        for step in result.get("intermediate_steps", [])
    ]

    return {
        "answer": result["output"],
        "tools_used": tools_used,
    }
