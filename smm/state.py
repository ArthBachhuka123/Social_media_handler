from typing import TypedDict 

from smm.schema import Draft, Review, TaskSpec, ResearchResult, ImageBrief

class PostState(TypedDict):

    request: str 
    draft: Draft | None 
    review: Review | None 
    task: TaskSpec | None
    research: ResearchResult | None
    image_brief: ImageBrief | None
    image_path: str | None
    image_error: str | None
    revision_count: int
    human_feedback: str | None
    final_caption: str | None 
    approval_status: str | None 
