"""Aggregates token usage and USD cost per agent, per run.

Kept separate from Langfuse: Langfuse gives you cost *in its UI*, but the
project spec calls for a first-class local cost dashboard too, and we don't
want the dashboard to be hard-dependent on a third-party service being up.
"""
from __future__ import annotations
import json
import time
from dataclasses import dataclass, field, asdict
from pathlib import Path

from config import settings

COST_LOG_PATH = Path(__file__).parent.parent / "dashboard" / "cost_log.jsonl"


@dataclass
class UsageRecord:
    run_id: str
    agent_name: str
    task_type: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return asdict(self)


def compute_cost(input_tokens: int, output_tokens: int) -> float:
    return (
        input_tokens / 1_000_000 * settings.input_token_price_per_1m
        + output_tokens / 1_000_000 * settings.output_token_price_per_1m
    )


def record_usage(
    run_id: str,
    agent_name: str,
    task_type: str,
    input_tokens: int,
    output_tokens: int,
) -> UsageRecord:
    cost = compute_cost(input_tokens, output_tokens)
    record = UsageRecord(
        run_id=run_id,
        agent_name=agent_name,
        task_type=task_type,
        input_tokens=input_tokens,
        output_tokens=output_tokens,
        cost_usd=cost,
    )
    COST_LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(COST_LOG_PATH, "a") as f:
        f.write(json.dumps(record.to_dict()) + "\n")
    return record


def load_all_records() -> list[dict]:
    if not COST_LOG_PATH.exists():
        return []
    with open(COST_LOG_PATH) as f:
        return [json.loads(line) for line in f if line.strip()]
