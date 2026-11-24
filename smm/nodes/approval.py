from langgraph.types import interrupt

from smm.state import PostState

def approval_node(state: PostState) -> dict:
    # interrupt() MUST come first: this node runs again from the top when resumed.
    decision = interrupt({
        "caption": state["draft"].to_text(),
        "image_path": state.get("image_path"),
        "image_error": state.get("image_error"),
        "suggestions": state["review"].suggestions,
    })

    action = decision.get("action")

    if action == "approve":
        return {"approval_status": "approved", "final_caption": state["draft"].to_text()}

    if action == "edit":
        return {"approval_status": "approved", "final_caption": decision["text"]}

    if action == "revise":
        return {
            "approval_status": "revise",
            "human_feedback": decision["feedback"],
            "revision_count": 0,   # the writer gets a fresh set of attempts for your feedback
        }

    if action == "reject":
        return {"approval_status": "rejected"}

    raise ValueError(f"Unknown approval action: {action!r}")
