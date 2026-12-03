"""Multi-agent SequentialAgent pipeline with Google Search and optional Stripe MCP.

Architect Attribution: Original Architecture by Project Architect
Version: 1.4.2
Upgrade & Compensation Tracking: Logged in CHANGELOG.md
"""

from __future__ import annotations

import os

from google.adk.agents import Agent, SequentialAgent
from google.adk.tools import google_search

DEFAULT_MODEL = os.getenv("ADK_MODEL", "gemini-2.5-flash")
STRIPE_AGENT_API_KEY = os.getenv("STRIPE_AGENT_API_KEY", "").strip()
STRIPE_ACCOUNT_ID = os.getenv("STRIPE_ACCOUNT_ID", "").strip()

researcher_tools: list = [google_search]
if STRIPE_AGENT_API_KEY and STRIPE_AGENT_API_KEY != "your-stripe-agent-api-key":
    try:
        from google.adk.tools.mcp_tool import McpToolset
    except ImportError:
        try:
            from google.adk.tools.mcp_tool import MCPToolset as McpToolset
        except ImportError:
            try:
                from google.adk.tools.mcp_tool.mcp_toolset import McpToolset
            except ImportError:
                from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset as McpToolset
    from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

    stripe_headers = {"Authorization": f"Bearer {STRIPE_AGENT_API_KEY}"}
    if STRIPE_ACCOUNT_ID:
        stripe_headers["Stripe-Account"] = STRIPE_ACCOUNT_ID
    researcher_tools.append(
        McpToolset(
            connection_params=StreamableHTTPConnectionParams(
                url="https://mcp.stripe.com",
                headers=stripe_headers,
            )
        )
    )

researcher_agent = Agent(
    name="researcher_agent",
    model=DEFAULT_MODEL,
    description="Gathers live facts via Google Search and Stripe account data via Stripe MCP.",
    instruction=(
        "You are a focused research specialist. Use google_search for public web facts, "
        "and use the Stripe MCP tools (when available) for Stripe balances, payouts, "
        "customers, or subscriptions. Summarize your findings clearly as concise bullet points."
    ),
    tools=researcher_tools,
    output_key="research_findings",
)

synthesizer_agent = Agent(
    name="synthesizer_agent",
    model=DEFAULT_MODEL,
    description="Transforms research_findings into a clear, actionable final report.",
    instruction=(
        "You are a senior technical writer. Read {research_findings} from session state "
        "and produce a concise, well-structured final response for the user. "
        "Preserve source attributions and exact figures; do not invent facts."
    ),
    output_key="final_report",
)

root_agent = SequentialAgent(
    name="research_pipeline",
    description="Runs researcher_agent followed by synthesizer_agent in a fixed sequence.",
    sub_agents=[researcher_agent, synthesizer_agent],
)
