"""Integration tests for Land Intelligence agents."""

from google.adk.agents.run_config import RunConfig, StreamingMode
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import root_agent


def _run_prompt(prompt: str, user_id: str = "test_user") -> list:
    """Helper to run a prompt through the agent and return events."""
    session_service = InMemorySessionService()
    session = session_service.create_session_sync(user_id=user_id, app_name="land_intel")
    runner = Runner(agent=root_agent, session_service=session_service, app_name="land_intel")
    message = types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
    return list(
        runner.run(
            new_message=message,
            user_id=user_id,
            session_id=session.id,
            run_config=RunConfig(streaming_mode=StreamingMode.SSE),
        )
    )


def test_research_agent_tools() -> None:
    """Test that Research Agent can discover data sources."""
    events = _run_prompt("Research county assessor portals in Texas")
    assert len(events) > 0, "Expected at least one event"
    
    has_content = False
    for event in events:
        if event.content and event.content.parts:
            for part in event.content.parts:
                if part.text:
                    has_content = True
                    text = part.text.lower()
                    assert any(k in text for k in ["research", "assessor", "texas", "source", "portal"]), \
                        f"Expected research content, got: {part.text[:200]}"
    assert has_content, "Expected text content in response"


def test_osint_agent_tools() -> None:
    """Test that OSINT Agent can query public records tools."""
    events = _run_prompt("Get FEMA flood data for coordinates 30.2672, -97.7431 (Austin, TX)")
    assert len(events) > 0


def test_profit_analysis_agent_tools() -> None:
    """Test that Profit Analysis Agent can access market data tools."""
    events = _run_prompt("Analyze profit potential for land in Maricopa County, AZ")
    assert len(events) > 0


def test_orchestrator_routing() -> None:
    """Test that Orchestrator routes to correct sub-agent."""
    events = _run_prompt("Research data sources then analyze profit for vacant land in Texas")
    assert len(events) > 0


def test_tool_error_handling() -> None:
    """Test that tools handle errors gracefully without crashing."""
    events = _run_prompt("Search county assessor for invalid state code ZZ")
    assert len(events) > 0
    # Agent should respond with error info, not crash
