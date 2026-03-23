from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from agentscope.message import Msg
from agentscope.pipeline import MsgHub, sequential_pipeline

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from common import build_agent, run_and_export_agentscope_example


EXAMPLE_ID = "04_multi_agent_handoff"
TASK = "Perform a simple planner-to-analyst handoff for the sample documents."


async def main() -> dict[str, object]:
    planner = build_agent(
        name="planner_agent",
        sys_prompt="You are a planner agent. Produce compact plans.",
        responses=[
            "Handoff: I propose scanning documents first, then extracting risks and actions.",
        ],
    )
    analyst = build_agent(
        name="analyst_agent",
        sys_prompt="You are an analyst agent. Convert plans into outcomes.",
        responses=[
            "Execution result: risks = onboarding delay; actions = automate onboarding and segment tracking.",
        ],
    )

    async def workflow() -> object:
        async with MsgHub(
            participants=[planner, analyst],
            announcement=Msg("system", TASK, "system"),
        ):
            return await sequential_pipeline([planner, analyst])

    return await run_and_export_agentscope_example(
        example_id=EXAMPLE_ID,
        task=TASK,
        agents=[planner, analyst],
        coroutine=workflow(),
        metadata={
            "framework": "AgentScope",
            "comparison_with": "AutoGen",
            "example_type": "multi_agent_handoff",
            "closest_official_agentscope_example": "examples/workflows/multiagent_conversation/main.py",
            "equivalence_status": "constructed_equivalent",
        },
        extra_files={
            "handoff_structure.json": {
                "participants": ["planner_agent", "analyst_agent"],
                "handoff_pattern": "plan_then_execute",
                "agentscope_primitives": ["MsgHub", "sequential_pipeline"],
            }
        },
    )


if __name__ == "__main__":
    asyncio.run(main())
