from langchain_groq import ChatGroq

from smm import config


def get_llm(temperature: float = 0) -> ChatGroq:
    """The only place ChatGroq is created, so retry and model settings live in one spot."""
    return ChatGroq(
        model=config.MODEL,
        temperature=temperature,
        # On a 429, the Groq SDK waits as long as the server says ("try again in 3.9s"), then retries.
        max_retries=6,
        # Turn off hidden "thinking": it counts toward the output-tokens-per-minute limit.
        reasoning_effort="none",
    )
