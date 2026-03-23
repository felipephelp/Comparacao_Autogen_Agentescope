from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from agentscope.message import Msg

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from common import build_agent, run_and_export_agentscope_example


EXAMPLE_ID = "01_basic_agent_chat"
TASK = "Explain what this repository demonstrates."


async def main() -> dict[str, object]:
    assistant = build_agent(
        name="basic_assistant",
        sys_prompt="You explain AgentScope examples in concise language.",
        responses=[
            "AutoGen can orchestrate autonomous agents, tools, and workflows in a reusable way.",
        ],
    )

    return await run_and_export_agentscope_example(
        example_id=EXAMPLE_ID,
        task=TASK,
        agents=[assistant],
        coroutine=assistant(Msg("user", TASK, "user")),
        metadata={
            "framework": "AgentScope",
            "comparison_with": "AutoGen",
            "example_type": "single_agent",
            "equivalence_status": "constructed_equivalent",
        },
        extra_files={
            "expected_behavior.md": (
                "- One assistant reply is generated.\n"
                "- No tool calls are required.\n"
            ),
        },
    )


if __name__ == "__main__":
    asyncio.run(main())
