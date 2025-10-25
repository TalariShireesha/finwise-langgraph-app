"""
This script writes the fintech LangGraph architecture visualization
into 'fintech_graph.mmd' for preview.
"""

import os

# Mermaid code you provided (kept 100% identical)
mermaid_code = """%%{init: {"theme": "base", "themeVariables": {
  "primaryColor": "#ffffff",
  "secondaryColor": "#ffffff",
  "tertiaryColor": "#ffffff",
  "primaryTextColor": "#4B0082",
  "lineColor": "#4B0082",
  "fontSize": "14px",
  "fontFamily": "Segoe UI"
}}}%%

graph TD

    %% --- Streamlit Input Layer ---
    A["💬 Streamlit User Input<br/>(Your financial question)"] --> L["🔣 Lambda<br/>(pre-processing logic)"]
    L --> P["🔁 Passthrough<br/>(passes intermediate context)"]
    P --> B["🧠 ChatPromptTemplate<br/>(formats query for LLM)"]

    %% --- LLM Core Processing ---
    B --> C["🤖 ChatOpenAI<br/>(decides which tools to use)"]

    %% --- Tool Decision and Branching ---
    C --> D1["🗃️ SQL Database Tool<br/>(fetch portfolio data)"]
    C --> D2["📚 Knowledge Base Search<br/>(financial education lookup)"]
    C --> D3["🧮 Python REPL Tool<br/>(data calculations & analysis)"]
    C --> D4["🌐 Tavily Search Tool<br/>(live market research)"]
    C --> D5["💹 Stock Price Tool<br/>(real-time stock prices)"]

    %% --- Results Consolidation ---
    D1 --> E["🧩 ToolsAgentOutputParser<br/>(combines all tool outputs)"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E

    %% --- Final Response to UI ---
    E --> F["💬 Final LLM Output<br/>(explanation & summary)"]
    F --> G["📱 Streamlit UI<br/>(response displayed to user)"]

    %% --- Styles ---
    classDef default fill:#ffffff,stroke:#4B0082,color:#4B0082,stroke-width:1.2px,font-weight:bold
    classDef input fill:#f2e9ff,stroke:#4B0082,color:#4B0082
    classDef process fill:#f3e8fd,stroke:#4B0082,color:#4B0082
    classDef llm fill:#e8defd,stroke:#4B0082,color:#4B0082
    classDef tool fill:#f8f8ff,stroke:#4B0082,color:#4B0082
    classDef output fill:#f3e8fd,stroke:#4B0082,color:#4B0082

    class A,G input
    class L,P,B,C process
    class D1,D2,D3,D4,D5 tool
    class E,F output
"""

# Path to save the .mmd file
output_path = os.path.join(os.getcwd(), "fintech_graph.mmd")

# Write the Mermaid diagram to the file
with open(output_path, "w", encoding="utf-8") as file:
    file.write(mermaid_code.strip())

print(f"✅ Mermaid graph saved to: {output_path}")
print("👉 Open 'fintech_graph.mmd' in VS Code and click 'Preview Mermaid Diagram' to view it.")
