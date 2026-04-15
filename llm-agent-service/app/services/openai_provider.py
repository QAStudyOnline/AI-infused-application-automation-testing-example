import logging

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, ToolMessage
from langchain_core.tools import BaseTool
from langchain_openai import ChatOpenAI

from app.api.schemas import ChatResponse, UsageInfo
from app.services.base_llm_provider import BaseLLMProvider

logger = logging.getLogger(__name__)


class OpenAIProvider(BaseLLMProvider):
    """LLM provider using LangChain ChatOpenAI with tool-calling agent loop."""

    def __init__(self, api_key: str, model: str):
        self._model_name = model
        self._llm = ChatOpenAI(
            model=model,
            api_key=api_key,
        )

    async def chat_completion(
        self, messages: list[BaseMessage]
    ) -> ChatResponse:
        result = await self._llm.ainvoke(messages)

        token_usage = result.response_metadata.get("token_usage", {})

        return ChatResponse(
            chat_id="",
            response=result.content if isinstance(result.content, str) else str(result.content),
            model=result.response_metadata.get("model_name", self._model_name),
            usage=UsageInfo(
                prompt_tokens=token_usage.get("prompt_tokens", 0),
                completion_tokens=token_usage.get("completion_tokens", 0),
                total_tokens=token_usage.get("total_tokens", 0),
            ),
        )

    async def agent_completion(
        self,
        messages: list[BaseMessage],
        tools: list[BaseTool],
        max_iterations: int = 5,
    ) -> ChatResponse:
        tools_by_name = {t.name: t for t in tools}
        llm_with_tools = self._llm.bind_tools(tools)

        running_messages: list[BaseMessage] = list(messages)
        total_usage = UsageInfo()

        for iteration in range(max_iterations):
            result: AIMessage = await llm_with_tools.ainvoke(running_messages)

            token_usage = result.response_metadata.get("token_usage", {})
            total_usage.prompt_tokens += token_usage.get("prompt_tokens", 0)
            total_usage.completion_tokens += token_usage.get("completion_tokens", 0)
            total_usage.total_tokens += token_usage.get("total_tokens", 0)

            if not result.tool_calls:
                content = result.content if isinstance(result.content, str) else str(result.content)
                return ChatResponse(
                    chat_id="",
                    response=content,
                    model=result.response_metadata.get("model_name", self._model_name),
                    usage=total_usage,
                )

            running_messages.append(result)

            for tool_call in result.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                tool_id = tool_call["id"]

                logger.info("Tool call [iter=%d]: %s(%s)", iteration + 1, tool_name, tool_args)

                tool_fn = tools_by_name.get(tool_name)
                if tool_fn is None:
                    tool_output = f"Error: tool '{tool_name}' not found."
                else:
                    try:
                        tool_output = await tool_fn.ainvoke(tool_args)
                    except Exception as exc:
                        logger.error("Tool %s failed: %s", tool_name, exc)
                        tool_output = f"Error executing tool '{tool_name}': {exc}"

                running_messages.append(
                    ToolMessage(content=str(tool_output), tool_call_id=tool_id)
                )

        final_result: AIMessage = await self._llm.ainvoke(running_messages)
        content = final_result.content if isinstance(final_result.content, str) else str(final_result.content)
        return ChatResponse(
            chat_id="",
            response=content,
            model=self._model_name,
            usage=total_usage,
        )

    async def list_models(self) -> list[str]:
        return [self._model_name]

    async def health_check(self) -> bool:
        try:
            await self._llm.ainvoke([HumanMessage(content="ping")])
            return True
        except Exception as exc:
            logger.warning("LLM health check failed: %s", exc)
            return False
