from smm.llm import get_llm
from smm.prompts import REVIEWER_SYSTEM
from smm.schema import Review
from smm.state import PostState

reviewer_llm = get_llm(0).with_structured_output(Review)

def reviewer_node(state: PostState) -> dict:
    draft = state["draft"]
    task = state["task"]
    research = state.get("research")
    context = f"Topic: {task.topic}\nAudience: {task.audience}\nTone: {task.tone}"
    if research: 
        context += (
            "\n\nResearch the caption must be based on:\n"
            f"{research.to_text()}\n\n"
            "Any statistic, date, or news claim in the caption that is NOT supported "
            "by this research is an issue."
        )
    human_msg = f"""Review the following Instagram caption draft: \n {draft.to_text()}
    \n\n Context: {context}"""

    # On a re-review, check the previous issues instead of starting from scratch.
    # Without this, the reviewer finds brand-new nitpicks every round and never approves.
    previous = state.get("review")
    if previous and previous.issues:
        previous_issues = "\n".join(f"- {i}" for i in previous.issues)
        human_msg += (
            "\n\nThis is a revised draft. In your previous review you raised these issues:\n"
            f"{previous_issues}\n\n"
            "First check whether each of them is now fixed. Only raise a NEW issue if it is a "
            "serious problem that would make the post unpublishable. Minor polish goes in "
            "'suggestions', not 'issues'."
        )

    review = reviewer_llm.invoke([("system", REVIEWER_SYSTEM), ("human", human_msg)])

    if review.verdict == "approve" and review.issues:
        print("⚠ Reviewer approved but listed issues; forcing 'revise'")
        review.verdict = "revise"

    return {"review": review}