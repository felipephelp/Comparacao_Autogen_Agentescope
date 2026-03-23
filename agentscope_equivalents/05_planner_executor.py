from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from agentscope.message import Msg
from agentscope.pipeline import MsgHub, sequential_pipeline

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from common import (
    PROJECT_ROOT,
    build_agent,
    build_toolkit,
    list_text_files_tool,
    run_and_export_agentscope_example,
    tool_use,
)


EXAMPLE_ID = "05_planner_executor"
TARGET_DIR = PROJECT_ROOT / "AutoGen" / "data"
TASK = f"Run planner/executor workflow for {TARGET_DIR}"


async def main() -> dict[str, object]:
    planner = build_agent(
        name="planner",
        sys_prompt="Create short executable plans.",
        responses=[
            "Plan: 1) enumerate text-like files in data, 2) return a concise inventory.",
        ],
    )
    executor = build_agent(
        name="executor",
        sys_prompt="Execute the planner's instructions using tools.",
        responses=[
            tool_use(
                name="list_text_files_tool",
                call_id="list_text_files_1",
                arguments={"path": str(TARGET_DIR), "recursive": True},
            ),
            "Execution complete: text-like files were listed from the data folder.",
        ],
        toolkit=build_toolkit(list_text_files_tool),
    )

    async def workflow() -> object:
        async with MsgHub(
            participants=[planner, executor],
            announcement=Msg("system", TASK, "system"),
        ):
            return await sequential_pipeline([planner, executor])

    return await run_and_export_agentscope_example(
        example_id=EXAMPLE_ID,
        task=TASK,
        agents=[planner, executor],
        coroutine=workflow(),
        metadata={
            "framework": "AgentScope",
            "comparison_with": "AutoGen",
            "example_type": "planner_executor",
            "closest_official_agentscope_example": "examples/workflows/multiagent_conversation/main.py",
            "equivalence_status": "constructed_equivalent",
        },
        extra_files={
            "plan_expectation.json": {
                "plan_steps": ["enumerate text files", "summarize inventory"],
                "tool_expected": "list_text_files_tool",
            }
        },
    )


if __name__ == "__main__":
    asyncio.run(main())
