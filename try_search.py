from langchain_groq import ChatGroq

from smm import config
from smm.tools.search import web_search

# --- Part 1: what the LLM sees ---
print("NAME:", web_search.name)
print("DESCRIPTION:", web_search.description)
print("ARGS:", web_search.args)

# --- Part 2: call the tool yourself (no LLM) ---
results = web_search.invoke({"query": "AI agent news this week"})
for r in results[:2]:
    print("\n-", r["title"], "\n ", r["url"])

# --- Part 3: let the LLM decide whether to call it ---
llm = ChatGroq(model=config.MODEL, temperature=0).bind_tools([web_search])

for question in [
    "What are the latest developments in AI agents this month?",
    "Write a two-line poem about coffee.",
]:
    response = llm.invoke(question)
    print(f"\nQ: {question}")
    print("tool_calls:", response.tool_calls)
