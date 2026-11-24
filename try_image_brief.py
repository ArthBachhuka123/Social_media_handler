from smm.nodes.image_brief import image_brief_node
from smm.schema import Draft, TaskSpec

draft = Draft(
    hook="Your AI agent isn't failing because it's dumb. It's failing because it's alone. 🤖",
    body="Most production failures come from missing guardrails,\nnot weak models.\n\nAdd checks. Add limits. Add a human.",
    hashtags=["#AIAgents", "#MachineLearning", "#BuildInPublic"],
    cta="Save this for your next build 💾",
)
task = TaskSpec(topic="Why AI agents fail in production", audience="developers",
                tone="punchy and informative", needs_research=False)

brief = image_brief_node({"draft": draft, "task": task})["image_brief"]
print("CONCEPT:", brief.concept)
print("PROMPT: ", brief.prompt)
print("RATIO:  ", brief.aspect_ratio)
