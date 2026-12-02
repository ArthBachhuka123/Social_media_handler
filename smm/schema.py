from pydantic import BaseModel, Field
from typing import Literal 

class Draft(BaseModel):
    """An Instagram caption written by the Writer."""

    hook: str = Field(
        description="The scroll-stopping first line, under 125 characters (shown before '... more')"
    )
    body: str = Field(
        description="The main caption: short lines with line breaks, easy to skim on a phone"
    )
    hashtags: list[str] = Field(description="3-5 relevant hashtags, each starting with #")
    cta: str = Field(
        description="A call to action that ends the caption: comment, save, share, or follow"
    )

    def to_text(self) -> str:
        return f"{self.hook}\n\n{self.body}\n\n{self.cta}\n\n{' '.join(self.hashtags)}"

class Review(BaseModel):
    """The Reviewer's evaluation of a Draft."""

    clarity: int = Field(ge=1, le=10, description="How clear and easy to read the post is, 1-10")

    engaging: int = Field(ge=1, le=10, description="How likely the post is to get likes/comments, 1-10")

    issues: list[str] = Field(
        description="Problems that MUST be fixed before publishing. Empty if none."
    )

    suggestions: list[str] = Field(
        description="Optional improvements that are nice to have but not required."
    )

    verdict: Literal["approve", "revise"] = Field(
        description="'revise' if there are any issues, otherwise 'approve'"
    )

class TaskSpec(BaseModel): 
    """The planner's structured interpretation of the user's request"""

    topic: str = Field(description="The specific subject of the post")

    audience: str = Field(description="Who the post is for, e.g. 'students new to AI'")

    tone: str = Field(description="The voice of the caption, e.g. 'fun and casual', 'inspiring'")

    needs_research: bool = Field(
        description="True if the post needs recent news, trends, statistics, or facts that may "
                    "have changed recently. False for evergreen topics like tips or motivation."
    )

class Fact(BaseModel):
    claim: str = Field(description="One specific, verifiable fact relevant to the topic")

    source_url: str = Field(description="URL of the search result this fact came from")


class ResearchResult(BaseModel):
    """Structured research produced by the Research agent."""

    summary: str = Field(description="2-3 sentence overview of what the research found")

    facts: list[Fact] = Field(description="3-6 key facts, each with its source URL")

    def to_text(self) -> str:
        facts = "\n".join ({f" - {fact.claim} (source: {fact.source_url})" for fact in self.facts })
        return f"Summary: {self.summary} \n\n Facts:\n {facts}"


class ImageBrief(BaseModel):
    """ Visual plan for the post's image, written by the image brief node"""

    concept: str = Field(description= "1-2 sentences: what image shows and how connects to the caption")

    prompt: str = Field(
        description="Detailed prompt for the image model: subject, composition, style, "
                    "lighting, color palette. Visual description only. No text, words or logos."
    )

    aspect_ratio: Literal["1:1", "4:5"] = Field(description= "'4:5' portrait (best for instagram feed reach) or '1:1' square")

    
