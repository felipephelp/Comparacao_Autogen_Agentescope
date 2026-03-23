from __future__ import annotations

import asyncio
import os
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


EXAMPLE_ID = "09_human_in_the_loop"
TARGET_DIR = PROJECT_ROOT / "AutoGen" / "data" / "documents"


async def main() -> dict[str, object]:
    reviewer = build_agent(
        name="reviewer",
        sys_prompt="Propose one actionable next step and wait for human approval.",
        responses=[
            "Proposal: run file inventory on data/documents and summarize key files.",
        ],
    )

    proposal = await reviewer(Msg("user", f"Propose next action for: {TARGET_DIR}", "user"))
    proposal_text = proposal.get_text_content() or ""

    human_decision = os.getenv("HUMAN_APPROVAL", "approve").strip().lower()
    approved = human_decision in {"approve", "approved", "yes", "y", "true", "1"}

    if approved:
        task = f"Human approved. Execute the proposed action for: {TARGET_DIR}"
        executor = build_agent(
            name="executor",
            sys_prompt="Execute only approved actions.",
            responses=[
                tool_use(
                    name="list_directory_tool",
                    call_id="human_approved_1",
                    arguments={"path": str(TARGET_DIR)},
                ),
                "Execution finished after human approval.",
            ],
            toolkit=build_toolkit(list_directory_tool),
        )
    else:
        task = "Human rejected the action. Confirm that execution is skipped."
        executor = build_agent(
            name="executor",
            sys_prompt="If approval is missing, do not execute tools.",
            responses=[
                "Execution skipped because the human reviewer rejected the action.",
            ],
        )

    return await run_and_export_agentscope_example(
        example_id=EXAMPLE_ID,
        task=task,
        agents=[executor],
        coroutine=executor(Msg("user", task, "user")),
        metadata={
            "framework": "AgentScope",
            "comparison_with": "AutoGen",
            "example_type": "human_in_the_loop",
            "closest_official_agentscope_example": "not_found_constructed_example",
            "equivalence_status": "constructed_equivalent",
            "approved": approved,
        },
        extra_files={
            "human_decisions.json": {
                "proposal": proposal_text,
                "raw_decision_env": human_decision,
                "approved": approved,
            }
        },
    )


if __name__ == "__main__":
    asyncio.run(main())
