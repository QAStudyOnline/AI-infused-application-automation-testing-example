from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_core.tools import BaseTool

from app.api.schemas import ChatResponse
from app.services.openai_provider import OpenAIProvider


def _ai_message(content="Hello", tool_calls=None, usage=None):
    """Build a mock AIMessage with response_metadata."""
    msg = MagicMock(spec=AIMessage)
    msg.content = content
    msg.tool_calls = tool_calls or []
    msg.response_metadata = {
        "token_usage": usage or {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15},
        "model_name": "test-model",
    }
    return msg


def _make_tool(name="test_tool"):
    tool = AsyncMock(spec=BaseTool)
    tool.name = name
    tool.ainvoke = AsyncMock(return_value="tool result")
    return tool


@pytest.fixture
def provider():
    with patch("app.services.openai_provider.ChatOpenAI") as mock_cls:
        mock_llm = AsyncMock()
        mock_cls.return_value = mock_llm
        p = OpenAIProvider(api_key="fake-key", model="test-model")
        p._llm = mock_llm
        yield p


async def test_chat_completion(provider):
    provider._llm.ainvoke = AsyncMock(return_value=_ai_message("Hello world"))

    messages = [HumanMessage(content="Hi")]
    result = await provider.chat_completion(messages)

    assert isinstance(result, ChatResponse)
    assert result.response == "Hello world"
    assert result.usage.prompt_tokens == 10
    assert result.usage.total_tokens == 15


async def test_agent_completion_no_tool_call(provider):
    provider._llm.bind_tools = MagicMock(return_value=provider._llm)
    provider._llm.ainvoke = AsyncMock(return_value=_ai_message("Direct answer"))

    messages = [SystemMessage(content="sys"), HumanMessage(content="Hi")]
    result = await provider.agent_completion(messages, tools=[_make_tool()], max_iterations=5)

    assert result.response == "Direct answer"


async def test_agent_completion_with_tool_call(provider):
    tool_call_msg = _ai_message(
        content="",
        tool_calls=[{"name": "test_tool", "args": {"city": "Kyiv"}, "id": "call_1"}],
    )
    final_msg = _ai_message(content="Wear a jacket")

    mock_bound = AsyncMock()
    mock_bound.ainvoke = AsyncMock(side_effect=[tool_call_msg, final_msg])
    provider._llm.bind_tools = MagicMock(return_value=mock_bound)

    tool = _make_tool("test_tool")
    messages = [HumanMessage(content="What to wear?")]
    result = await provider.agent_completion(messages, tools=[tool], max_iterations=5)

    assert result.response == "Wear a jacket"
    tool.ainvoke.assert_awaited_once_with({"city": "Kyiv"})


async def test_agent_completion_unknown_tool(provider):
    tool_call_msg = _ai_message(
        content="",
        tool_calls=[{"name": "nonexistent", "args": {}, "id": "call_x"}],
    )
    final_msg = _ai_message(content="Sorry, failed")

    mock_bound = AsyncMock()
    mock_bound.ainvoke = AsyncMock(side_effect=[tool_call_msg, final_msg])
    provider._llm.bind_tools = MagicMock(return_value=mock_bound)

    tool = _make_tool("other_tool")
    messages = [HumanMessage(content="test")]
    result = await provider.agent_completion(messages, tools=[tool], max_iterations=5)

    assert result.response == "Sorry, failed"


async def test_agent_completion_tool_exception(provider):
    tool_call_msg = _ai_message(
        content="",
        tool_calls=[{"name": "test_tool", "args": {}, "id": "call_e"}],
    )
    final_msg = _ai_message(content="Error handled")

    mock_bound = AsyncMock()
    mock_bound.ainvoke = AsyncMock(side_effect=[tool_call_msg, final_msg])
    provider._llm.bind_tools = MagicMock(return_value=mock_bound)

    tool = _make_tool("test_tool")
    tool.ainvoke = AsyncMock(side_effect=RuntimeError("API down"))

    messages = [HumanMessage(content="test")]
    result = await provider.agent_completion(messages, tools=[tool], max_iterations=5)

    assert result.response == "Error handled"


async def test_agent_completion_max_iterations(provider):
    """When tool keeps being called, loop stops at max_iterations and falls through."""
    tool_call_msg = _ai_message(
        content="",
        tool_calls=[{"name": "test_tool", "args": {}, "id": "call_loop"}],
    )
    final_msg = _ai_message(content="Gave up")

    mock_bound = AsyncMock()
    mock_bound.ainvoke = AsyncMock(return_value=tool_call_msg)
    provider._llm.bind_tools = MagicMock(return_value=mock_bound)
    provider._llm.ainvoke = AsyncMock(return_value=final_msg)

    tool = _make_tool("test_tool")
    messages = [HumanMessage(content="test")]
    result = await provider.agent_completion(messages, tools=[tool], max_iterations=2)

    assert mock_bound.ainvoke.await_count == 2
    assert result.response == "Gave up"


async def test_agent_completion_accumulates_usage(provider):
    usage1 = {"prompt_tokens": 10, "completion_tokens": 5, "total_tokens": 15}
    usage2 = {"prompt_tokens": 20, "completion_tokens": 8, "total_tokens": 28}

    tool_call_msg = _ai_message(
        content="",
        tool_calls=[{"name": "test_tool", "args": {}, "id": "call_u"}],
        usage=usage1,
    )
    final_msg = _ai_message(content="Done", usage=usage2)

    mock_bound = AsyncMock()
    mock_bound.ainvoke = AsyncMock(side_effect=[tool_call_msg, final_msg])
    provider._llm.bind_tools = MagicMock(return_value=mock_bound)

    tool = _make_tool("test_tool")
    messages = [HumanMessage(content="test")]
    result = await provider.agent_completion(messages, tools=[tool], max_iterations=5)

    assert result.usage.prompt_tokens == 30
    assert result.usage.completion_tokens == 13
    assert result.usage.total_tokens == 43


async def test_health_check_success(provider):
    provider._llm.ainvoke = AsyncMock(return_value=_ai_message("pong"))
    assert await provider.health_check() is True


async def test_health_check_failure(provider):
    provider._llm.ainvoke = AsyncMock(side_effect=RuntimeError("down"))
    assert await provider.health_check() is False
