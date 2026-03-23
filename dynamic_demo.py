from __future__ import annotations

import asyncio
import json
import os
import re
import sys
from contextlib import contextmanager
from copy import deepcopy
from pathlib import Path
from typing import Any, Sequence

from agentscope.message import Msg
from agentscope.pipeline import MsgHub, sequential_pipeline, stream_printing_messages

os.environ.setdefault("AGENTSCOPE_DISABLE_CONSOLE_OUTPUT", "true")


COMPARISON_ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = COMPARISON_ROOT.parent
AUTOGEN_ROOT = PROJECT_ROOT / "AutoGen"
AUTOGEN_SRC = AUTOGEN_ROOT / "src"
AUTOGEN_EXAMPLES = AUTOGEN_ROOT / "examples"
AGENTSCOPE_EQUIV = COMPARISON_ROOT / "agentscope_equivalents"

for path in [AUTOGEN_SRC, AUTOGEN_EXAMPLES, AGENTSCOPE_EQUIV]:
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from autogen_infrastructure.agents_factory import build_replay_assistant  # noqa: E402
from autogen_infrastructure.model_client import tool_call_result  # noqa: E402
from autogen_infrastructure.tools_registry import file_explorer_tools  # noqa: E402
from common import build_agent, build_toolkit, list_directory_tool, list_text_files_tool, tool_use  # noqa: E402


DEFAULT_DOCUMENTS_DIR = PROJECT_ROOT / "AutoGen" / "data" / "documents"
DEFAULT_DATA_DIR = PROJECT_ROOT / "AutoGen" / "data"
DEFAULT_TASKS = {
    "01_basic_agent_chat": "Explain what this repository demonstrates.",
    "02_tools_file_explorer": "Inspect this directory and summarize what exists: ../AutoGen/data/documents",
    "04_multi_agent_handoff": "Perform a simple planner-to-analyst handoff for the sample documents.",
    "05_planner_executor": "Run planner/executor workflow for ../AutoGen/data",
    "06_reflection_loop": "Produce a revised final plan after reflection.",
    "09_human_in_the_loop": "Human approved. Execute the proposed action for: ../AutoGen/data/documents",
}


def _display_text(value: str) -> str:
    replacements = [
        (str(DEFAULT_DOCUMENTS_DIR), "../AutoGen/data/documents"),
        (str(DEFAULT_DATA_DIR), "../AutoGen/data"),
        (str(AUTOGEN_ROOT), "../AutoGen"),
        (str(COMPARISON_ROOT), "."),
    ]
    result = value
    for source, target in replacements:
        result = result.replace(source, target)
    return result


def _to_jsonable(value: Any) -> Any:
    if isinstance(value, (str, int, float, bool)) or value is None:
        return _display_text(value) if isinstance(value, str) else value
    if isinstance(value, Path):
        return _display_text(str(value))
    if isinstance(value, dict):
        return {str(k): _to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_to_jsonable(v) for v in value]
    if hasattr(value, "model_dump"):
        return _to_jsonable(value.model_dump(mode="json"))
    if hasattr(value, "__dict__"):
        return _to_jsonable(vars(value))
    return str(value)


@contextmanager
def _working_directory(path: Path):
    previous = Path.cwd()
    os.chdir(path)
    try:
        yield
    finally:
        os.chdir(previous)


def _compact(text: str, max_chars: int = 110) -> str:
    normalized = " ".join(text.strip().split())
    if len(normalized) <= max_chars:
        return normalized
    return normalized[: max_chars - 3] + "..."


def _basic_agent_reply(task: str) -> str:
    lowered = task.strip().lower()
    if "repository" in lowered and "demonstrates" in lowered:
        return (
            "This repository demonstrates side-by-side AutoGen and AgentScope examples, "
            "highlighting equivalent agent workflows, tool usage, and architectural trade-offs."
        )
    if lowered.startswith("explain"):
        return f"This example gives a concise explanation of the request: {_compact(task, 90)}"
    return f"Concise answer: {_compact(task, 90)}"


def _resolve_candidate_path(raw: str) -> Path | None:
    cleaned = raw.strip().strip('"').strip("'").strip(",.;)")
    if not cleaned:
        return None

    direct = Path(cleaned)
    candidates: list[Path] = []
    if direct.is_absolute():
        candidates.append(direct)
    else:
        candidates.extend(
            [
                (COMPARISON_ROOT / direct).resolve(),
                (PROJECT_ROOT / direct).resolve(),
                (Path.cwd() / direct).resolve(),
            ]
        )

    for candidate in candidates:
        if candidate.exists():
            return candidate
    return None


def _extract_requested_path(text: str) -> tuple[str | None, Path | None]:
    for raw in re.findall(r"[A-Za-z]:\\[^\n\r]+", text):
        candidate = _resolve_candidate_path(raw)
        if candidate is not None:
            return raw.strip().strip('"').strip("'").strip(",.;)"), candidate
    for raw in re.findall(r"(?:\.\.?[\\/][^\s\"']+)+", text):
        candidate = _resolve_candidate_path(raw)
        if candidate is not None:
            return raw.strip().strip('"').strip("'").strip(",.;)"), candidate
    for token in text.split():
        cleaned = token.strip().strip('"').strip("'").strip(",.;)")
        candidate = _resolve_candidate_path(token)
        if candidate is not None:
            return cleaned, candidate
    return None, None


def _extract_existing_path(text: str) -> Path | None:
    _, candidate = _extract_requested_path(text)
    return candidate


def _count_files(target: Path) -> int:
    if not target.exists():
        return 0
    if target.is_file():
        return 1
    return sum(1 for item in target.iterdir() if item.is_file())


def _text_like_files(target: Path) -> int:
    if not target.exists() or not target.is_dir():
        return 0
    allowed = {".txt", ".md", ".csv", ".json", ".py"}
    return sum(1 for item in target.rglob("*") if item.is_file() and item.suffix.lower() in allowed)


def _scenario_output(scenario_id: str, task: str, approval: str) -> dict[str, Any]:
    approved = approval.strip().lower() in {"approve", "approved", "yes", "y", "true", "1"}

    if scenario_id == "01_basic_agent_chat":
        return {
            "task": task,
            "final_output": _basic_agent_reply(task),
        }

    if scenario_id == "02_tools_file_explorer":
        target_input, target = _extract_requested_path(task)
        target = target or DEFAULT_DOCUMENTS_DIR
        return {
            "task": task,
            "target_input": target_input or "../AutoGen/data/documents",
            "target_path": target,
            "final_output": f"The folder contains {_count_files(target)} project files. Inspection completed successfully.",
        }

    if scenario_id == "04_multi_agent_handoff":
        excerpt = _compact(task)
        return {
            "task": task,
            "planner_output": f"Handoff: I propose decomposing the request '{excerpt}' into scan, analyze, and summarize.",
            "final_output": f"Execution result: plan derived from '{excerpt}' and converted into actions.",
        }

    if scenario_id == "05_planner_executor":
        target_input, target = _extract_requested_path(task)
        target = target or DEFAULT_DATA_DIR
        return {
            "task": task,
            "target_input": target_input or "../AutoGen/data",
            "target_path": target,
            "planner_output": f"Plan: 1) enumerate text-like files in {target.name}, 2) summarize the inventory.",
            "final_output": f"Execution complete: {_text_like_files(target)} text-like files were listed from the requested folder.",
        }

    if scenario_id == "06_reflection_loop":
        return {
            "task": task,
            "draft_v1": f"Draft v1: solve '{_compact(task, 80)}' with a first-pass plan.",
            "critique": "Critique: the first draft needs validation, comparison, and clearer output framing.",
            "final_output": f"Draft v2: {_compact(task, 80)} + validation checklist.",
        }

    if scenario_id == "09_human_in_the_loop":
        target_input, target = _extract_requested_path(task)
        target = target or DEFAULT_DOCUMENTS_DIR
        return {
            "task": task,
            "target_input": target_input or "../AutoGen/data/documents",
            "target_path": target,
            "proposal": f"Proposal: inspect {target.name} and summarize the key files.",
            "approved": approved,
            "final_output": (
                "Execution finished after human approval."
                if approved
                else "Execution skipped because the human reviewer rejected the action."
            ),
        }

    raise ValueError(f"Unsupported scenario: {scenario_id}")


def _autogen_row(message: Any) -> dict[str, Any]:
    return {
        "message_type": type(message).__name__,
        "source": getattr(message, "source", ""),
        "content": _to_jsonable(getattr(message, "content", None)),
    }


def _agentscope_row(msg: Msg) -> dict[str, Any]:
    if msg.has_content_blocks("tool_use"):
        message_type = "ToolCallRequestEvent"
        content = list(msg.get_content_blocks("tool_use"))
    elif msg.has_content_blocks("tool_result"):
        message_type = "ToolCallExecutionEvent"
        content = list(msg.get_content_blocks("tool_result"))
    else:
        message_type = "TextMessage"
        content = msg.get_text_content() or ""
    return {
        "message_type": message_type,
        "source": msg.name,
        "content": _to_jsonable(content),
    }


def _transcript_from_rows(rows: Sequence[dict[str, Any]]) -> str:
    blocks: list[str] = []
    for row in rows:
        blocks.append(f"## {row['source']} ({row['message_type']})")
        if isinstance(row["content"], str):
            blocks.append(row["content"])
        else:
            blocks.append("```json\n" + json.dumps(row["content"], indent=2, ensure_ascii=False) + "\n```")
        blocks.append("")
    return "\n".join(blocks).strip()


async def _run_autogen_async(scenario_id: str, task: str, approval: str) -> dict[str, Any]:
    plan = _scenario_output(scenario_id, task, approval)

    if scenario_id == "01_basic_agent_chat":
        runner = build_replay_assistant(
            name="basic_assistant",
            responses=[plan["final_output"]],
            system_message="You explain the input task in a concise deterministic way.",
        )
    elif scenario_id == "02_tools_file_explorer":
        runner = build_replay_assistant(
            name="file_explorer_agent",
            responses=[
                tool_call_result(
                    name="list_directory",
                    arguments={"path": plan["target_input"]},
                    call_id="list_docs_dynamic",
                ),
                plan["final_output"],
            ],
            tools=file_explorer_tools(),
            system_message="Inspect folders with tools first and then summarize them.",
        )
    elif scenario_id == "04_multi_agent_handoff":
        planner = build_replay_assistant(
            name="planner_agent",
            responses=[plan["planner_output"]],
            system_message="You are a planner agent. Produce compact plans.",
        )
        analyst = build_replay_assistant(
            name="analyst_agent",
            responses=[plan["final_output"]],
            system_message="You are an analyst agent. Convert plans into outcomes.",
        )
        from autogen_agentchat.teams import RoundRobinGroupChat

        runner = RoundRobinGroupChat([planner, analyst], max_turns=2)
    elif scenario_id == "05_planner_executor":
        planner = build_replay_assistant(
            name="planner",
            responses=[plan["planner_output"]],
            system_message="Create short executable plans.",
        )
        executor = build_replay_assistant(
            name="executor",
            responses=[
                tool_call_result(
                    name="list_text_files",
                    arguments={"path": plan["target_input"], "recursive": True},
                    call_id="list_text_files_dynamic",
                ),
                plan["final_output"],
            ],
            tools=file_explorer_tools(),
            system_message="Execute the planner's instructions using tools.",
        )
        from autogen_agentchat.teams import RoundRobinGroupChat

        runner = RoundRobinGroupChat([planner, executor], max_turns=2)
    elif scenario_id == "06_reflection_loop":
        runner = build_replay_assistant(
            name="reflection_agent",
            responses=[plan["draft_v1"], plan["critique"], plan["final_output"]],
            system_message="Draft, critique, and then produce a revised plan.",
        )
        await runner.run(task="Create the first draft.")
        await runner.run(task="Critique your previous draft.")
    elif scenario_id == "09_human_in_the_loop":
        reviewer = build_replay_assistant(
            name="reviewer",
            responses=[plan["proposal"]],
            system_message="Propose one actionable next step and wait for human approval.",
        )
        await reviewer.run(task=f"Propose next action for: {plan['target_input']}")
        if plan["approved"]:
            runner = build_replay_assistant(
                name="executor",
                responses=[
                    tool_call_result(
                        name="list_directory",
                        arguments={"path": plan["target_input"]},
                        call_id="human_dynamic",
                    ),
                    plan["final_output"],
                ],
                tools=file_explorer_tools(),
                system_message="Execute only approved actions.",
            )
        else:
            runner = build_replay_assistant(
                name="executor",
                responses=[plan["final_output"]],
                system_message="If approval is missing, do not execute tools.",
            )
    else:
        raise ValueError(f"Unsupported scenario: {scenario_id}")

    result = await runner.run(task=plan["task"])
    rows = [_autogen_row(msg) for msg in result.messages]
    return {
        "framework": "AutoGen",
        "task": plan["task"],
        "final_output": rows[-1]["content"] if rows else "",
        "rows": rows,
        "transcript": _transcript_from_rows(rows),
        "tool_calls": [row for row in rows if "ToolCall" in row["message_type"]],
    }


async def _run_agentscope_async(scenario_id: str, task: str, approval: str) -> dict[str, Any]:
    plan = _scenario_output(scenario_id, task, approval)

    if scenario_id == "01_basic_agent_chat":
        agents = [
            build_agent(
                name="basic_assistant",
                sys_prompt="You explain the input task in a concise deterministic way.",
                responses=[plan["final_output"]],
            )
        ]
        coroutine = agents[0](Msg("user", plan["task"], "user"))
    elif scenario_id == "02_tools_file_explorer":
        agents = [
            build_agent(
                name="file_explorer",
                sys_prompt="Inspect folders with tools first and then summarize them.",
                responses=[
                    tool_use(
                        name="list_directory_tool",
                        call_id="list_docs_dynamic",
                        arguments={"path": plan["target_input"]},
                    ),
                    plan["final_output"],
                ],
                toolkit=build_toolkit(list_directory_tool),
            )
        ]
        coroutine = agents[0](Msg("user", plan["task"], "user"))
    elif scenario_id == "04_multi_agent_handoff":
        planner = build_agent(
            name="planner_agent",
            sys_prompt="You are a planner agent. Produce compact plans.",
            responses=[plan["planner_output"]],
        )
        analyst = build_agent(
            name="analyst_agent",
            sys_prompt="You are an analyst agent. Convert plans into outcomes.",
            responses=[plan["final_output"]],
        )
        agents = [planner, analyst]

        async def workflow() -> object:
            async with MsgHub(participants=agents, announcement=Msg("system", plan["task"], "system")):
                return await sequential_pipeline(agents)

        coroutine = workflow()
    elif scenario_id == "05_planner_executor":
        planner = build_agent(
            name="planner",
            sys_prompt="Create short executable plans.",
            responses=[plan["planner_output"]],
        )
        executor = build_agent(
            name="executor",
            sys_prompt="Execute the planner's instructions using tools.",
            responses=[
                    tool_use(
                        name="list_text_files_tool",
                        call_id="list_text_files_dynamic",
                        arguments={"path": plan["target_input"], "recursive": True},
                    ),
                plan["final_output"],
            ],
            toolkit=build_toolkit(list_text_files_tool),
        )
        agents = [planner, executor]

        async def workflow() -> object:
            async with MsgHub(participants=agents, announcement=Msg("system", plan["task"], "system")):
                return await sequential_pipeline(agents)

        coroutine = workflow()
    elif scenario_id == "06_reflection_loop":
        assistant = build_agent(
            name="reflection_assistant",
            sys_prompt="Draft, critique, and then produce a revised plan.",
            responses=[plan["draft_v1"], plan["critique"], plan["final_output"]],
        )
        agents = [assistant]

        async def workflow() -> object:
            await assistant(Msg("user", "Create the first draft.", "user"))
            await assistant(Msg("user", "Critique your previous draft.", "user"))
            return await assistant(Msg("user", plan["task"], "user"))

        coroutine = workflow()
    elif scenario_id == "09_human_in_the_loop":
        reviewer = build_agent(
            name="reviewer",
            sys_prompt="Propose one actionable next step and wait for human approval.",
            responses=[plan["proposal"]],
        )
        await reviewer(Msg("user", f"Propose next action for: {plan['target_input']}", "user"))
        if plan["approved"]:
            executor = build_agent(
                name="executor",
                sys_prompt="Execute only approved actions.",
                responses=[
                    tool_use(
                        name="list_directory_tool",
                        call_id="human_dynamic",
                        arguments={"path": plan["target_input"]},
                    ),
                    plan["final_output"],
                ],
                toolkit=build_toolkit(list_directory_tool),
            )
        else:
            executor = build_agent(
                name="executor",
                sys_prompt="If approval is missing, do not execute tools.",
                responses=[plan["final_output"]],
            )
        agents = [executor]
        coroutine = executor(Msg("user", plan["task"], "user"))
    else:
        raise ValueError(f"Unsupported scenario: {scenario_id}")

    rows = [{"message_type": "TextMessage", "source": "user", "content": plan["task"]}]
    async for msg, is_last in stream_printing_messages(agents, coroutine):
        if is_last:
            rows.append(_agentscope_row(deepcopy(msg)))

    return {
        "framework": "AgentScope",
        "task": plan["task"],
        "final_output": rows[-1]["content"] if rows else "",
        "rows": rows,
        "transcript": _transcript_from_rows(rows),
        "tool_calls": [row for row in rows if "ToolCall" in row["message_type"]],
    }


def run_comparison(scenario_id: str, task: str, approval: str) -> dict[str, dict[str, Any]]:
    with _working_directory(COMPARISON_ROOT):
        return {
            "AutoGen": asyncio.run(_run_autogen_async(scenario_id, task, approval)),
            "AgentScope": asyncio.run(_run_agentscope_async(scenario_id, task, approval)),
        }
