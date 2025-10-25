"""
Utility functions for tool management.
"""

from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits.sql.toolkit import SQLDatabaseToolkit
from langchain_openai import ChatOpenAI
from langchain.tools import Tool
import sqlite3

# ------------------------------------------
# Initialize database connection and toolkit
# ------------------------------------------
db = SQLDatabase.from_uri("sqlite:///fintech.db")
llm = ChatOpenAI(model="gpt-4o-mini")

# Properly initialized toolkit instance
toolkit = SQLDatabaseToolkit(db=db, llm=llm)

# ------------------------------------------
# Custom Local DB Tool for Stock Prices
# ------------------------------------------
def get_stock_price_from_db(symbol: str) -> str:
    """Retrieve stock price for a given symbol from the local database."""
    try:
        conn = sqlite3.connect("fintech.db")
        cursor = conn.cursor()
        cursor.execute("SELECT price FROM stocks WHERE symbol = ?", (symbol.upper(),))
        result = cursor.fetchone()
        conn.close()

        if result:
            return f"The current stock price of {symbol.upper()} is ${result[0]}"
        else:
            return f"Stock data for {symbol.upper()} not found in the database."
    except Exception as e:
        return f"Error fetching stock price: {str(e)}"

# ------------------------------------------
# Register the custom tool
# ------------------------------------------
get_stock_price_tool = Tool(
    name="get_stock_price_from_db",
    func=get_stock_price_from_db,
    description="Fetch stock price for a given symbol from the local database"
)

# ------------------------------------------
# Export both toolkit and custom tool
# ------------------------------------------
__all__ = ["toolkit", "get_stock_price_tool"]
