import pytest
from pydantic import ValidationError

from app.api.schemas import ChatRequest, ChatResponse, UsageInfo


def test_chat_request_valid():
    req = ChatRequest(chat_id="abc", message="Hello")
    assert req.chat_id == "abc"
    assert req.message == "Hello"
    assert req.system_prompt is None


def test_chat_request_missing_fields():
    with pytest.raises(ValidationError):
        ChatRequest(chat_id="abc")

    with pytest.raises(ValidationError):
        ChatRequest(message="Hello")


def test_chat_response_defaults():
    resp = ChatResponse(chat_id="c1", response="Hi", model="m")
    assert resp.usage.prompt_tokens == 0
    assert resp.usage.completion_tokens == 0
    assert resp.usage.total_tokens == 0


def test_usage_info_defaults():
    usage = UsageInfo()
    assert usage.prompt_tokens == 0
    assert usage.completion_tokens == 0
    assert usage.total_tokens == 0
