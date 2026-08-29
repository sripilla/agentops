"""Shared LLM-call helper used by all three agents.

Every call goes through here so tracing and cost tracking are automatic and
consistent — individual agents never touch the Anthropic client directly.
"""
from __future__ import annotations
from typing import Optional

import anthropic
from tenacity import retry, stop_after_attempt, wait_exponential

from config import settings
from tracing import langfuse_client as lf
from tracing.cost_tracker import record_usage

_client = anthropic.Anthropic(api_key=settings.anthropic_api_key)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def _call_claude(system: str, user_message: str, max_tokens: int) -> anthropic.types.Message:
    return _client.messages.create(
        model=settings.anthropic_model,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user_message}],
    )


def call_agent(
    *,
    trace_parent,
    run_id: str,
    agent_name: str,
    task_type: str,
    system_prompt: str,
    user_message: str,
    max_tokens: Optional[int] = None,
) -> str:
    """Call Claude on behalf of one agent, with tracing + cost logging.

    Returns the text of the response. Raises on repeated failure (after
    retries) — callers should decide whether to fail the whole run or
    degrade gracefully.
    """
    max_tokens = max_tokens or settings.agent_max_tokens

    with lf.span(
        trace_parent,
        name=f"{agent_name}.generate",
        input_data={"user_message": user_message},
        metadata={"task_type": task_type},
    ) as span:
        message = _call_claude(system_prompt, user_message, max_tokens)
        text = "".join(block.text for block in message.content if block.type == "text")

        usage = {
            "input": message.usage.input_tokens,
            "output": message.usage.output_tokens,
        }
        lf.log_generation(
            span,
            name=f"{agent_name}.llm_call",
            model=settings.anthropic_model,
            input_data=user_message,
            output_data=text,
            usage=usage,
        )
        record_usage(
            run_id=run_id,
            agent_name=agent_name,
            task_type=task_type,
            input_tokens=message.usage.input_tokens,
            output_tokens=message.usage.output_tokens,
        )
        return text
