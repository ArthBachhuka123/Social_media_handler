from langgraph.types import RetryPolicy

from smm.state import PostState
from smm.tools.image_gen import ImageGenError, generate_image


def image_gen_node(state: PostState) -> dict:
    """Turn the image brief into an actual image file. No LLM here, just the API call."""
    brief = state["image_brief"]
    try:
        path = generate_image(brief.prompt, brief.aspect_ratio)
    except ImageGenError as e:
        if e.retryable:
            raise  # let LangGraph's RetryPolicy try again
        # Permanent failure (no credits, bad token...): don't crash and lose the caption.
        # Record the error so the human approval step can show it.
        print(f"  image_gen: FAILED permanently: {e}")
        return {"image_path": None, "image_error": str(e)}

    print(f"  image_gen: saved {path}")
    return {"image_path": path, "image_error": None}


def should_retry_image(exc: Exception) -> bool:
    """Retry only errors the tool marked as retryable (timeouts, 429, 5xx)."""
    return isinstance(exc, ImageGenError) and exc.retryable


IMAGE_RETRY = RetryPolicy(max_attempts=3, initial_interval=2.0, retry_on=should_retry_image)
