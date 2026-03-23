from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from agentscope.message import Msg

CURRENT_DIR = Path(__file__).resolve().parent
if str(CURRENT_DIR) not in sys.path:
    sys.path.insert(0, str(CURRENT_DIR))

from common import (
    PROJECT_ROOT,
    build_agent,
    build_toolkit,
    list_directory_tool,
    run_and_export_agentscope_example,
    tool_use,
)


EXAMPLE_ID = "02_tools_file_explorer"
TARGET_DIR = PROJECT_ROOT / "AutoGen" / "data" / "documents"
TASK = f"Inspect this directory and summarize what exists: {TARGET_DIR}"


async def main() -> dict[str, object]:
    assistant = build_agent(
        name="file_explorer",
        sys_prompt="Inspect folders with tools first and then summarize them.",
        responses=[
            tool_use(
                name="list_directory_tool",
                call_id="list_directory_1",
                arguments={"path": str(TARGET_DIR)},
            ),
            "The folder contains two project files. Both are ready for downstream analysis.",
        ],
        toolkit=build_toolkit(list_directory_tool),
    )

    return await run_and_export_agentscope_example(
        example_id=EXAMPLE_ID,
        task=TASK,
        agents=[assistant],
        coroutine=assistant(Msg("user", TASK, "user")),
        metadata={
            "framework": "AgentScope",
            "comparison_with": "AutoGen",
            "example_type": "tool_call",
            "closest_official_agentscope_example": "examples/agent/react_agent/main.py",
            "equivalence_status": "constructed_equivalent",
        },
        extra_files={
            "expected_summary.json": {
                "tool_used": "list_directory_tool",
                "expected_files": [
                    "project_overview.txt",
                    "quarterly_report.txt",
                ],
            }
        },
    )


if __name__ == "__main__":
    asyncio.run(main())
