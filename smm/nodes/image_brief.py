from smm.llm import get_llm
from smm.prompts import IMAGE_BRIEF_SYSTEM
from smm.schema import ImageBrief
from smm.state import PostState

# Creative task (like the writer), so a moderate temperature for varied visual ideas
image_brief_llm = get_llm(0.7).with_structured_output(ImageBrief)

def image_brief_node(state: PostState) -> dict:
    draft = state["draft"]
    task = state["task"]
    human_msg = (
        f"Design the image for this Instagram caption.\n\n"
        f"Caption:\n{draft.to_text()}\n\n"
        f"Tone: {task.tone}"
    )

    brief = image_brief_llm.invoke([("system", IMAGE_BRIEF_SYSTEM), ("human", human_msg)])

    return {"image_brief": brief}
