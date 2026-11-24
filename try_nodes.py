from smm.nodes.writer import writer_node
from smm.nodes.reviewer import reviewer_node

state = {
    "request": "Write about why AI agents fail in production. Professional tone.",
    "draft": None,
    "review": None,
    "revision_count": 0,
}

state.update(writer_node(state))      # ← this merge is what LangGraph will do for us
state.update(reviewer_node(state))
print("Round 1 verdict:", state["review"].verdict, "| issues:", state["review"].issues)

# If it needs revision, run the writer once more
if state["review"].verdict == "revise":
    state.update(writer_node(state))
    state.update(reviewer_node(state))
    print("Round 2 verdict:", state["review"].verdict, "| issues:", state["review"].issues)

print("\nFINAL DRAFT (revision", state["revision_count"], "):\n")
print(state["draft"].to_text())