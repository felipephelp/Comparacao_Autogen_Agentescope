from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from agentscope.message import Msg

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from common import build_agent, run_and_export_agentscope_example


EXAMPLE_ID = "06_reflection_loop"
TASK = "Produce a revised final plan after reflection."


async def main() -> dict[str, object]:
    assistant = build_agent(
        name="reflection_assistant",
        sys_prompt="Draft, critique, and then produce a revised plan.",
        responses=[
            "Draft v1: explore repository, gather outputs, and summarize patterns.",
            "Critique: the draft is missing validation and output comparison.",
            "Draft v2: Build explorer + deterministic sample outputs + validation checklist.",
        ],
    )

    async def workflow() -> object:
        await assistant(Msg("user", "Create the first draft.", "user"))
        await assistant(Msg("user", "Critique your previous draft.", "user"))
        return await assistant(Msg("user", TASK, "user"))

    return await run_and_export_agentscope_example(
        example_id=EXAMPLE_ID,
        task=TASK,
        agents=[assistant],
        coroutine=workflow(),
        metadata={
            "framework": "AgentScope",
            "comparison_with": "AutoGen",
            "example_type": "reflection_loop",
            "closest_official_agentscope_example": "not_found_constructed_example",
            "equivalence_status": "constructed_equivalent",
        },
        extra_files={
            "reflection_cycles.json": {
                "stages": ["draft_v1", "critique", "draft_v2"],
                "implementation_note": "Built manually with repeated agent calls.",
            }
        },
    )


if __name__ == "__main__":
    asyncio.run(main())
