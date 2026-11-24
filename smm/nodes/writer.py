from smm.llm import get_llm
from smm.prompts import WRITER_SYSTEM
from smm.schema import Draft
from smm.state import PostState

writer_llm = get_llm(0.7).with_structured_output(Draft)

def writer_node(state: PostState) -> dict:
    review = state.get("review")
    task = state.get("task")
    research = state.get("research")
    human_feedback = state.get("human_feedback")
    context = f"Topic: {task.topic}\nAudience: {task.audience}\nTone: {task.tone}"
    if research:
        context += (
            f"\n\nResearch (use ONLY these facts for any claims, numbers or news; "
            f"do not invent statistics):\n{research.to_text()}"
        ) 

    if review is None : 
        human_msg = (
    f"Write an Instagram caption.\n\n {context}"
        )
        revision_count = state.get("revision_count", 0)
    else:
        issues = "\n".join(f" -{issue}" for issue in
        review.issues) 
        suggestions = "\n".join(f" -{suggestion}" for suggestion in review.suggestions)

        human_msg = (
        f"Write an Instagram caption.\n\n{context}\n\n"

        f"Previous draft: \n {state["draft"].to_text()}\n\n"
        f"The reviewer had following issues. Fix all: \n{issues}\n\n" 
        f"Optional suggestions: \n{suggestions}\n\n"
        )
        revision_count = state["revision_count"] + 1

    if human_feedback:
        human_msg += f"\n\n The human editor has requested these changes(HIGHEST PRIORITY):\n{human_feedback}" 
    draft = writer_llm.invoke([("system", WRITER_SYSTEM), ("human", human_msg)])

    return {"draft": draft, "revision_count": revision_count, "human_feedback":None}

