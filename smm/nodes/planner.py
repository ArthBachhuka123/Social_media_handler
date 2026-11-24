from smm.llm import get_llm
from smm.schema import TaskSpec
from smm.state import PostState
from smm.prompts import PLANNER_SYSTEM

planner_llm = get_llm(0).with_structured_output(TaskSpec)

def planner_node(state: PostState)-> dict:
    task = planner_llm.invoke([("system", PLANNER_SYSTEM), ("human", state["request"])])

    return {"task": task}

