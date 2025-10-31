"""
Tests for Agent B.
"""
import pytest
from src.agents.agent_b import AgentB


@pytest.mark.asyncio
async def test_agent_initialization():
    """Test agent initialization."""
    agent = AgentB(headless=True)
    await agent.start()
    assert agent.navigator is not None
    await agent.close()


@pytest.mark.asyncio
async def test_agent_navigation():
    """Test agent navigation."""
    async with AgentB(headless=True) as agent:
        success = await agent.navigate("https://example.com")
        assert success is True


@pytest.mark.asyncio
async def test_agent_task_execution():
    """Test agent task execution."""
    async with AgentB(headless=True, save_screenshots=False, save_states=False) as agent:
        result = await agent.execute_task("Navigate to https://example.com")
        
        assert result is not None
        assert "task_id" in result
        assert "status" in result


@pytest.mark.asyncio
async def test_agent_page_info():
    """Test getting page information."""
    async with AgentB(headless=True) as agent:
        await agent.navigate("https://example.com")
        info = await agent.get_page_info()
        
        assert info is not None
        assert "url" in info
        assert "title" in info

