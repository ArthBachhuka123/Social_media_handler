import json
from datetime import date

from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage

from smm import config
from smm.llm import get_llm
from smm.prompts import RESEARCH_SYSTEM, RESEARCH_EXTRACT_SYSTEM
from smm.schema import ResearchResult
from smm.state import PostState
from smm.tools.search import web_search

TOOLS = {web_search.name: web_search}

agent_llm = get_llm(0).bind_tools(list(TOOLS.values()))

extract_llm = get_llm(0).with_structured_output(ResearchResult)

def research_node(state: PostState) -> dict :
    task = state["task"]
    messages = [
        SystemMessage(content=RESEARCH_SYSTEM.format(today=date.today().isoformat())),
        HumanMessage(content=f"Research the topic '{task.topic}' for an Instagram post."
        f" The audience is '{task.audience}' and the tone is '{task.tone}'."),
    ]

    for step in range (config.MAX_SEARCH_STEPS):
        response = agent_llm.invoke(messages)
        messages.append(response)

        if not response.tool_calls:
            print(f"Research completed after {step} steps.")
            break
        
        for call in response.tool_calls:
            print(f"  research: {call['name']}({call['args']})")
            tool = TOOLS.get(call["name"])
            result = tool.invoke(call["args"]) if tool else f"Unknown tool: {call['name']}"
            preview = result if isinstance(result, str) else f"{len(result)} results"
            print(f"    → {preview[:120]}")
            messages.append(ToolMessage(
                content=json.dumps(result, ensure_ascii=False),
                tool_call_id=call["id"],
            ))
    else:
        print(f"  research: hit MAX_SEARCH_STEPS ({config.MAX_SEARCH_STEPS})")

    # ---- Phase 2: structured extraction (no tools) ----
    research = extract_llm.invoke([SystemMessage(RESEARCH_EXTRACT_SYSTEM), *messages[1:]])
    return {"research": research} 

