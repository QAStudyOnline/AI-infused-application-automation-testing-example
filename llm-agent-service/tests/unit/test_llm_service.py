from unittest.mock import AsyncMock, MagicMock

import pytest
from langchain_core.messages import AIMessage, HumanMessage

from app.api.schemas import ChatRequest, ChatResponse, UsageInfo
from app.services.llm_service import LLMService, _NO_TOOL_INDICATORS, _TOOL_NUDGE


def _make_response(text: str = "OK") -> ChatResponse:
    return ChatResponse(
        chat_id="", response=text, model="m", usage=UsageInfo()
    )


async def test_chat_appends_history(mock_provider):
    svc = LLMService(
        provider=mock_provider, model="m",
        default_system_prompt="sys", max_context_messages=20,
    )
    req = ChatRequest(chat_id="c1", message="Hello")
    await svc.chat(req)

    history = svc._history["c1"]
    assert len(history) == 2
    assert isinstance(history[0], HumanMessage)
    assert isinstance(history[1], AIMessage)
    assert history[0].content == "Hello"
    assert history[1].content == "Test response"


async def test_chat_trims_history(mock_provider):
    svc = LLMService(
        provider=mock_provider, model="m",
        default_system_prompt="sys", max_context_messages=4,
    )
    for i in range(5):
        await svc.chat(ChatRequest(chat_id="c1", message=f"msg{i}"))

    assert len(svc._history["c1"]) == 4


async def test_chat_no_tools_uses_chat_completion(mock_provider):
    svc = LLMService(
        provider=mock_provider, model="m",
        default_system_prompt="sys", max_context_messages=20,
    )
    await svc.chat(ChatRequest(chat_id="c1", message="Hi"))

    mock_provider.chat_completion.assert_awaited_once()
    mock_provider.agent_completion.assert_not_awaited()


async def test_chat_with_tools_uses_agent_completion(mock_provider):
    fake_tool = MagicMock()
    fake_tool.name = "test_tool"
    svc = LLMService(
        provider=mock_provider, model="m",
        default_system_prompt="sys", max_context_messages=20,
        tools=[fake_tool],
    )
    await svc.chat(ChatRequest(chat_id="c1", message="Hi"))

    mock_provider.agent_completion.assert_awaited_once()
    mock_provider.chat_completion.assert_not_awaited()


async def test_agent_retry_on_refusal(mock_provider):
    refusal = _make_response("I don't have access to weather data.")
    good = _make_response("Wear a jacket, it's cold.")
    mock_provider.agent_completion = AsyncMock(side_effect=[refusal, good])

    fake_tool = MagicMock()
    fake_tool.name = "tool"
    svc = LLMService(
        provider=mock_provider, model="m",
        default_system_prompt="sys", max_context_messages=20,
        tools=[fake_tool], max_agent_retries=2,
    )
    resp = await svc.chat(ChatRequest(chat_id="c1", message="What to wear?"))

    assert resp.response == "Wear a jacket, it's cold."
    assert mock_provider.agent_completion.await_count == 2


async def test_agent_no_retry_on_good_response(mock_provider):
    good = _make_response("It's sunny, wear shorts.")
    mock_provider.agent_completion = AsyncMock(return_value=good)

    fake_tool = MagicMock()
    fake_tool.name = "tool"
    svc = LLMService(
        provider=mock_provider, model="m",
        default_system_prompt="sys", max_context_messages=20,
        tools=[fake_tool], max_agent_retries=3,
    )
    resp = await svc.chat(ChatRequest(chat_id="c1", message="What to wear?"))

    assert resp.response == "It's sunny, wear shorts."
    assert mock_provider.agent_completion.await_count == 1


async def test_agent_retry_appends_nudge(mock_provider):
    refusal = _make_response("As an AI, I cannot check the weather.")
    mock_provider.agent_completion = AsyncMock(return_value=refusal)

    fake_tool = MagicMock()
    fake_tool.name = "tool"
    svc = LLMService(
        provider=mock_provider, model="m",
        default_system_prompt="sys", max_context_messages=20,
        tools=[fake_tool], max_agent_retries=2,
    )
    await svc.chat(ChatRequest(chat_id="c1", message="Weather?"))

    second_call_messages = mock_provider.agent_completion.call_args_list[1][0][0]
    human_msgs = [m for m in second_call_messages if isinstance(m, HumanMessage)]
    assert any(_TOOL_NUDGE in m.content for m in human_msgs)


async def test_chat_rollback_on_error(mock_provider):
    mock_provider.chat_completion.side_effect = RuntimeError("LLM down")
    svc = LLMService(
        provider=mock_provider, model="m",
        default_system_prompt="sys", max_context_messages=20,
    )
    with pytest.raises(RuntimeError):
        await svc.chat(ChatRequest(chat_id="c1", message="Hello"))

    assert len(svc._history["c1"]) == 0


async def test_clear_history(mock_provider):
    svc = LLMService(
        provider=mock_provider, model="m",
        default_system_prompt="sys", max_context_messages=20,
    )
    await svc.chat(ChatRequest(chat_id="c1", message="Hi"))
    assert len(svc._history["c1"]) == 2

    result = svc.clear_history("c1")
    assert result is True
    assert "c1" not in svc._history


def test_looks_like_tool_refusal():
    for indicator in _NO_TOOL_INDICATORS:
        text = f"Sorry, {indicator} real-time weather."
        assert LLMService._looks_like_tool_refusal(text) is True

    assert LLMService._looks_like_tool_refusal("It's 20°C in Kyiv.") is False
