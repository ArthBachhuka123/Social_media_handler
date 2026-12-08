# Agentic Social Media Content Generation

An ongoing collaborative project exploring stateful AI agent workflows for automated social media content generation using Python, LangChain and LangGraph.

## Overview

The objective of this project is to develop a modular agentic system that can transform a user's natural language request into researched, reviewed and visually supported social media content.

Rather than relying on a single LLM call, the system divides the task into specialized stages, each responsible for a specific part of the content generation process. These stages communicate through a shared workflow state and use conditional routing to determine subsequent actions.

The project also incorporates human feedback and approval before finalizing the generated content.

## Key Features

- Graph-based agent orchestration using LangGraph.
- Shared workflow state using TypedDict.
- Structured LLM outputs and schema validation using Pydantic.
- Conditional routing based on task requirements.
- LLM-driven web research and information extraction.
- Automated content generation and review.
- Iterative revision based on reviewer feedback.
- Image brief generation and AI-based image generation.
- Human-in-the-loop approval, editing and revision.
- In-memory state checkpointing and workflow resumption.
- Retry mechanisms for transient API and network failures.
- Modular separation of workflow nodes, prompts and external tools.

## System Architecture

```mermaid
flowchart TD
    A[User Request] --> B[Planner]
    B --> C{Research Required?}
    C -->|Yes| D[Research Node]
    C -->|No| E[Writer]
    D --> E
    E --> F[Reviewer]
    F --> G{Review Decision}
    G -->|Revision Required| H{Revision Limit Reached?}
    H -->|No| E
    H -->|Yes| Z[Terminate Workflow]
    G -->|Approved| I[Image Brief]
    I --> J[Image Generation]
    J --> K[Human Approval]
    K -->|Approve or Edit| L[Final Caption]
    K -->|Request Revision| E
    K -->|Reject| Z
```

## Workflow Components

| Component | Responsibility |
|---|---|
| Planner | Interprets the user's request and determines the content requirements. |
| Research | Retrieves relevant web information when research is required. |
| Writer | Generates structured social media content using the available context. |
| Reviewer | Evaluates generated content and provides revision suggestions. |
| Image Brief | Generates a visual brief based on the approved draft. |
| Image Generation | Generates and saves an image using Cloudflare Workers AI. |
| Human Approval | Allows the user to approve, edit, request revisions or reject the generated content. |

## Shared State Management

The workflow maintains a common state (`PostState`) containing information generated throughout execution.

The state includes:

- Original user request.
- Task specifications.
- Research results.
- Generated drafts.
- Reviewer feedback.
- Revision count.
- Image generation brief and output.
- Human feedback.
- Final caption and approval status.

Individual nodes read relevant fields from the shared state and return updates as the workflow progresses.

This architecture supports conditional execution, iterative refinement and workflow resumption through LangGraph's checkpointing mechanism.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Core development |
| LangGraph | Stateful workflow orchestration |
| LangChain | LLM integration and tool calling |
| Groq | LLM inference |
| Pydantic | Structured outputs and schema validation |
| DDGS | Web search |
| Cloudflare Workers AI | Image generation |
| FLUX.1-schnell | Image generation model |
| HTTPX | HTTP requests and API integration |
| Pillow | Image processing |
| uv | Dependency and environment management |

## Repository Structure

```text
Social_media_handler/
│
├── smm/
│   ├── nodes/
│   │   ├── planner.py
│   │   ├── research.py
│   │   ├── writer.py
│   │   ├── reviewer.py
│   │   ├── image_brief.py
│   │   ├── image_gen.py
│   │   └── approval.py
│   │
│   ├── tools/
│   │   ├── search.py
│   │   └── image_gen.py
│   │
│   ├── graph.py
│   ├── state.py
│   ├── schema.py
│   ├── prompts.py
│   ├── config.py
│   └── llm.py
│
├── outputs/
│   └── images/
│
├── run_graph.py
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
└── README.md
```

The repository also contains individual scripts used during development to experiment with workflow nodes, LLM integration and external tools.

## Installation and Setup

### Prerequisites

- Python 3.12 or later
- uv package manager
- Groq API credentials
- Cloudflare Workers AI credentials

### 1. Clone the repository

```bash
git clone https://github.com/ArthBachhuka123/Social_media_handler.git
cd Social_media_handler
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
CLOUDFLARE_ACCOUNT_ID=your_cloudflare_account_id
CLOUDFLARE_API_TOKEN=your_cloudflare_api_token
```

Never commit API credentials or environment files to the repository.

The configured LLM and workflow revision limits can be modified in `smm/config.py`.

### 4. Run the workflow

```bash
uv run python run_graph.py
```

The current entry point contains an example content generation request. This request can be modified in `run_graph.py`.

## Human-in-the-Loop Interaction

Once the workflow generates a draft and attempts image generation, execution pauses for human feedback.

The user can choose to:

- **Approve:** Accept the generated caption.
- **Edit:** Manually modify and finalize the caption.
- **Revise:** Provide feedback and restart the writing and review stages.
- **Reject:** Terminate the workflow.

The current implementation uses in-memory checkpointing to resume interrupted workflow execution.

## Technical Learning Objectives

This project provides a practical environment for exploring:

- Agentic system design.
- Graph-based workflow orchestration.
- Shared state and memory management.
- Structured LLM communication.
- Conditional execution and feedback loops.
- Integration of probabilistic LLM outputs with deterministic program logic.
- Human supervision of autonomous AI workflows.
- Error handling and workflow reliability.

## Current Limitations and Future Work

This project is currently under active development and should be considered an experimental prototype rather than a production-ready application.

Potential areas for further development include:

- Persistent state checkpointing using a database.
- Improved error handling and automated testing.
- More comprehensive evaluation of generated content.
- Improved control over information sharing between workflow nodes.
- Monitoring resource consumption and individual node performance.
- A dedicated user interface.
- Integration with social media publishing APIs.

A PostgreSQL Docker Compose configuration is included, but persistent database checkpointing has not yet been integrated into the active workflow.

## Contributors

- Mayank Agarwal
- Arth Bachhuka

This project is being developed collaboratively. Development, implementation and debugging are performed locally, with repository management and GitHub commits primarily handled by Arth.

The commit history therefore does not necessarily reflect the full distribution of individual development contributions.

## Project Status

**Ongoing development — Experimental prototype**
