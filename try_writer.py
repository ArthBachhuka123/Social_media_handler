from dotenv import load_dotenv
from langchain_groq import ChatGroq

from smm.schema import Draft

load_dotenv()

llm = ChatGroq(model="qwen/qwen3.8-27b", temperature=0.7)

# Wrap the LLM so it must return a Draft object
writer_llm = llm.with_structured_output(Draft)

draft = writer_llm.invoke(
    "Write a LinkedIn post about why AI agents fail in production. Professional tone."
)

print(type(draft))
print("HOOK:", draft.hook)
print("BODY:", draft.body)
print("HASHTAGS:", draft.hashtags)
print("CTA:", draft.cta)
