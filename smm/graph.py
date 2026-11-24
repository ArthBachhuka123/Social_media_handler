from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.graph import StateGraph, END, START

from smm import config 
from smm.nodes.writer import writer_node
from smm.nodes.reviewer import reviewer_node
from smm.nodes.planner import planner_node
from smm.nodes.research import research_node
from smm.nodes.image_brief import image_brief_node
from smm.nodes.approval import approval_node
from smm.nodes.image_gen import image_gen_node, IMAGE_RETRY
from smm.state import PostState

# The checkpointer saves state to storage and loads it back on resume. Loading arbitrary
# classes from storage is a security risk, so LangGraph only allows classes we list here.
SERDE = JsonPlusSerializer(allowed_msgpack_modules=[
    ("smm.schema", "TaskSpec"),
    ("smm.schema", "Fact"),
    ("smm.schema", "ResearchResult"),
    ("smm.schema", "Draft"),
    ("smm.schema", "Review"),
    ("smm.schema", "ImageBrief"),
])


def route_after_review(state: PostState) -> str:
    """Conditional edge: decide where to go after the reviewer. Pure Python, no LLM."""
    if state["review"].verdict == "approve":
        return "image_brief"
    if state["revision_count"] >= config.MAX_REVISIONS:
        # Only approved captions get an image. Stop here instead of spending image credits.
        print(f"⚠ Hit MAX_REVISIONS ({config.MAX_REVISIONS}) without approval; stopping, no image")
        return END
    return "writer"

def route_after_planner(state: PostState)-> str:
    """Branch: research only if planner says it's needed"""
    if state["task"].needs_research:
        return "research"
    return "writer"
    
def route_after_approval(state: PostState) -> str:
    """Conditional Edge: decides where to go after human feedback"""

    if state.get("approval_status") == "revise":
        return "writer"

    return END

def build_graph() -> StateGraph:
    builder = StateGraph(PostState)

    builder.add_node("writer", writer_node)
    builder.add_node("reviewer", reviewer_node)
    builder.add_node("planner", planner_node)
    builder.add_node("research", research_node)
    builder.add_node("image_brief", image_brief_node)
    builder.add_node("image_gen", image_gen_node, retry_policy=IMAGE_RETRY)
    builder.add_node("approval", approval_node)

    builder.add_edge(START, "planner")
    builder.add_conditional_edges(
        "planner",route_after_planner, ["research", "writer"])
    builder.add_edge("research", "writer")
    builder.add_edge("writer", "reviewer")
    builder.add_conditional_edges(
        "reviewer",
        route_after_review,
        ["writer", "image_brief", END]
    )
    builder.add_edge("image_brief", "image_gen")
    builder.add_edge("image_gen", "approval")
    builder.add_conditional_edges("approval", route_after_approval, ["writer", END])
    return builder.compile(checkpointer=InMemorySaver(serde=SERDE))

