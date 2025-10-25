"""
Utility functions for agent management (original stable version)
"""

from dotenv import load_dotenv
load_dotenv()

from datetime import datetime
from typing import List

# --- Core LangChain imports ---
from langchain.agents import initialize_agent, AgentType
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.tools import BaseTool

# --- Community tools & utilities ---
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit
from langchain_community.utilities.sql_database import SQLDatabase
from langchain_experimental.tools.python.tool import PythonREPLTool
from langchain_community.tools.tavily_search import TavilySearchResults

# --- OpenAI ---
from langchain_openai import ChatOpenAI

# --- Fintech-specific imports ---
from fintech_langgraph.utils.tools import toolkit, get_stock_price_tool
from fintech_langgraph.utils.custom_tools import search_knowledge_base


# -------------------------------------------------------------------
# Prompt setup
# -------------------------------------------------------------------
current_date = datetime.now().strftime("%Y-%m-%d")

PORTFOLIO_MANAGER_PROMPT = f"""
You are an expert **Portfolio Manager Agent** specializing in financial markets
and portfolio optimization.

Current Date: {current_date}

Your goals:
1. Help users manage investments and portfolios effectively.
2. Use SQLDatabase for portfolio queries.
3. Use PythonREPLTool for performing calculations.
4. Use Knowledge Base Search for financial education references.
5. Use Tavily Search for market research.
6. Use Stock Price Tool for real-time prices.
7. Explain reasoning in clear, educational language.
"""


def create_agent_prompt(system_prompt: str) -> ChatPromptTemplate:
    """
    Builds a reusable prompt template for the Portfolio Manager Agent.
    """
    return ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="chat_history", optional=True),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])


# -------------------------------------------------------------------
# Portfolio Manager Agent
# -------------------------------------------------------------------

def create_portfolio_manager_agent():
    """
    Builds and returns the Portfolio Manager Agent.
    """

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

    tools: List[BaseTool] = (
        toolkit.get_tools()
        + [
            search_knowledge_base,
            get_stock_price_tool,
            TavilySearchResults(max_results=5),
            PythonREPLTool(),
        ]
    )

    agent = initialize_agent(
        tools=tools,
        llm=llm,
        agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        verbose=True,
    )

    return agent
