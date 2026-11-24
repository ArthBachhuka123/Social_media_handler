from smm.nodes.research import research_node
from smm.schema import TaskSpec

task = TaskSpec(
    topic="Latest developments in AI agents this month",
    audience="Tech-savvy Instagram users",
    tone="informative and engaging",
    needs_research=True,
)

result = research_node({"task": task})["research"]

print("\nSUMMARY:", result.summary)
for f in result.facts:
    print(f"\n- {f.claim}\n  {f.source_url}")
