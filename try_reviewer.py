from dotenv import load_dotenv
from langchain_groq import ChatGroq

from smm.schema import Draft, Review
load_dotenv()

MODEL = "qwen/qwen3.8-27b"

RUBRIC = """A good LinkedIn post:
1. Hook: the first line makes a specific claim or asks a sharp question (not generic).
2. Clarity: short paragraphs, one idea each, no jargon without explanation.
3. Value: gives the reader at least one concrete insight or example.
4. CTA: ends with a question or action that invites comments.
5. Hashtags: 3-5, relevant, not generic spam."""

writer_llm = ChatGroq(model=MODEL, temperature=0.7).with_structured_output(Draft)

reviewer_llm = ChatGroq(model=MODEL, temperature=0.7).with_structured_output(Review)

draft = writer_llm.invoke(
    f"Write a LinkedIn post about why AI agents fail in production. Professional tone.Please follow this rubric: {RUBRIC}")

draft_text = f""" HOOK : {draft.hook}

BODY : {draft.body} 

HASHTAGS : {draft.hashtags}

CTA : {draft.cta} """ 

review = reviewer_llm.invoke([
    "system", "You are a LinkedIn content reviewer. Score the post against this rubric:\n\n"
    f"{RUBRIC}\n\n"
    "Approve if the post meets the rubric well enough to publish. It does not need to be perfect. "
    "Only list feedback that would meaningfully improve it.",
    
    "human",f"""review this LinkedIn post: \n\n{draft_text}"""
])


print("=== DRAFT ===")
print(draft_text)
print("\n=== REVIEW ===")
print("Verdict:   ", review.verdict)
print("Clarity:   ", review.clarity)
print("Engagement:", review.engaging)
print("issues:")
for item in review.issues:
    print("  -", item)

print("suggestions:")
for item in review.suggestions:
    print("  -", item)



