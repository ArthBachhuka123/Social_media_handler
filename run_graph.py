import uuid

from langgraph.types import Command

from smm.graph import build_graph

graph = build_graph()
config = {"configurable": {"thread_id": str(uuid.uuid4())}}   # one thread = one post

result = graph.invoke({"request": "make a post regarding the trending topics of instagram"}, config)

# Keep going as long as the graph is paused waiting for a human
while "__interrupt__" in result:
    payload = result["__interrupt__"][0].value

    print("\n" + "=" * 60)
    print(payload["caption"])
    print("=" * 60)
    print("Image:", payload["image_path"] or f"FAILED: {payload['image_error']}")
    if payload["suggestions"]:
        print("Reviewer suggestions:", *payload["suggestions"], sep="\n  - ")

    choice = input("\n[a]pprove  [e]dit  [r]evise  [x] reject > ").strip().lower()

    if choice == "a":
        decision = {"action": "approve"}
    elif choice == "e":
        decision = {"action": "edit", "text": input("Paste your final caption:\n")}
    elif choice == "r":
        decision = {"action": "revise", "feedback": input("What should change?\n")}
    else:
        decision = {"action": "reject"}

    result = graph.invoke(Command(resume=decision), config)

print("\nStatus:", result.get("approval_status"))
if result.get("final_caption"):
    print("Final caption:\n", result["final_caption"])
