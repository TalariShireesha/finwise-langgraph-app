from langchain.tools import tool
from fintech_langgraph.knowledge_base.chroma_manager import ChromaManager
import yfinance as yf

# ------------------------------
# Tool 1: Knowledge Base Search
# ------------------------------
@tool
def search_knowledge_base(query: str) -> str:
    """Search the knowledge base for relevant financial information.
    Use this tool when you need to provide educational content or context about financial concepts."""
    try:
        # Initialize ChromaManager
        chroma_manager = ChromaManager()

        # Perform the search
        results = chroma_manager.search_documents(query)

        if not results:
            return "No relevant information found in the knowledge base."

        # Format results for readability
        formatted_results = []
        for doc in results:
            formatted_results.append(
                f"Content: {doc['content']}\nSource: {doc['source']}\n"
            )

        return "\n".join(formatted_results)
    except Exception as e:
        return f"Error searching knowledge base: {str(e)}"


# ------------------------------
# Tool 2: Stock Price Retrieval
# ------------------------------
@tool
def get_stock_price(symbol: str) -> str:
    """Retrieve real-time stock price and related metrics."""
    try:
        stock = yf.Ticker(symbol)
        info = stock.info

        return f"""
Symbol: {symbol}
Current Price: ${info.get('currentPrice', 'N/A')}
52 Week High: ${info.get('fiftyTwoWeekHigh', 'N/A')}
52 Week Low: ${info.get('fiftyTwoWeekLow', 'N/A')}
Market Cap: ${info.get('marketCap', 'N/A')}
P/E Ratio: {info.get('trailingPE', 'N/A')}
Dividend Yield: {info.get('dividendYield', 'N/A')}
"""
    except Exception as e:
        return f"Error getting stock price for {symbol}: {str(e)}"
