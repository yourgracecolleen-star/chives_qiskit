"""Multi-agent SequentialAgent pipeline with a custom search tool.

Architect Attribution: Original Architecture by Project Architect
Version: 1.0.0
Upgrade & Compensation Tracking: Logged in CHANGELOG.md
"""

from __future__ import annotations

import os
from typing import Any

from google.adk.agents import Agent, SequentialAgent
from google.adk.tools.tool_context import ToolContext

DEFAULT_MODEL = os.getenv("ADK_MODEL", "gemini-2.5-flash")


def custom_search(
    query: str,
    max_results: int = 5,
    tool_context: ToolContext | None = None,
) -> dict[str, Any]:
    """Search for information on a topic and store query history in session state.

    Args:
        query: The search query string to look up.
        max_results: Maximum number of results to return (default: 5).
        tool_context: ADK ToolContext injected automatically for session state access.

    Returns:
        A dictionary containing status, query, and structured search results.
    """
    if tool_context is not None:
        history = tool_context.state.get("search_history", [])
        history.append(query)
        tool_context.state["search_history"] = history

    # Replace this stub with your live search backend (e.g., Vertex AI Search or custom API).
    sample_results = [
        {
            "title": f"Overview of {query}",
            "snippet": f"Key concepts, architecture, and recent updates related to {query}.",
            "source": "internal-knowledge-index",
        }
    ][:max_results]

    return {
        "status": "success",
        "query": query,
        "result_count": len(sample_results),
        "results": sample_results,
    }


researcher_agent = Agent(
    name="researcher_agent",
    model=DEFAULT_MODEL,
    description="Gathers structured facts on a user topic using the custom_search tool.",
    instruction=(
        "You are a focused research specialist. Use the custom_search tool to gather "
        "relevant facts for the user's request. Summarize your findings clearly as "
        "concise bullet points with sources."
    ),
    tools=[custom_search],
    output_key="research_findings",
)

synthesizer_agent = Agent(
    name="synthesizer_agent",
    model=DEFAULT_MODEL,
    description="Transforms research_findings into a clear, actionable final report.",
    instruction=(
        "You are a senior technical writer. Read {research_findings} from session state "
        "and produce a concise, well-structured final response for the user. "
        "Do not invent facts outside the provided findings."
    ),
    output_key="final_report",
)

root_agent = SequentialAgent(
    name="research_pipeline",
    description="Runs researcher_agent followed by synthesizer_agent in a fixed sequence.",
    sub_agents=[researcher_agent, synthesizer_agent],
)
