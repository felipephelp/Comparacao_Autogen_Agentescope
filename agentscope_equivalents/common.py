from __future__ import annotations

import asyncio
import json
import shutil
import sys
import time
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Sequence

from agentscope.agent import ReActAgent
from agentscope.formatter import FormatterBase
from agentscope.memory import InMemoryMemory
from agentscope.message import Msg, TextBlock, ToolUseBlock, ToolResultBlock
from agentscope.model import ChatModelBase, ChatResponse
from agentscope.pipeline import stream_printing_messages
from agentscope.tool import Toolkit, ToolResponse


COMPARISON_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = COMPARISON_ROOT.parent
AUTOGEN_ROOT = PROJECT_ROOT / "AutoGen"
AUTOGEN_SAMPLES = AUTOGEN_ROOT / "samples" / "expected_outputs"
OUTPUTS_ROOT = COMPARISON_ROOT / "outputs"

AUTOGEN_SRC = AUTOGEN_ROOT / "src"
if str(AUTOGEN_SRC) not in sys.path:
    sys.path.insert(0, str(AUTOGEN_SRC))

from autogen_infrastructure.tools_data import csv_head  # noqa: E402
from autogen_infrastructure.tools_fs import (  # noqa: E402
    list_directory,
    list_text_files,
    read_text_file,
)
from autogen_infrastructure.tools_text import keyword_hits  # noqa: E402


class PassthroughFormatter(FormatterBase):
    """Return messages as plain dictionaries for deterministic test runs."""

    async def format(self, msgs: list[Msg], **_: Any) -> list[dict[str, Any]]:
        return [msg.to_dict() for msg in msgs]


class ScriptedChatModel(ChatModelBase):
    """Simple queue-based model to emulate deterministic replies offline."""

    def __init__(
        self,
        *,
        responses: Sequence[str | Sequence[dict[str, Any]]],
        model_name: str = "scripted-model",
    ) -> None:
        super().__init__(model_name=model_name, stream=False)
        self._responses = list(responses)
        self._cursor = 0

    async def __call__(
        self,
        _messages: list[dict[str, Any]],
        **_: Any,
    ) -> ChatResponse:
        if self._cursor >= len(self._responses):
            raise RuntimeError(
                "ScriptedChatModel ran out of responses. "
                "Increase the scripted response list for this example.",
            )

        response = self._responses[self._cursor]
        self._cursor += 1
        if isinstance(response, str):
            content = [TextBlock(type="text", text=response)]
        else:
            content = list(response)
        return ChatResponse(content=content)


def tool_use(
    *,
    name: str,
    call_id: str,
    arguments: dict[str, Any],
) -> list[ToolUseBlock]:
    """Build one tool-use response block."""

    return [
        ToolUseBlock(
            type="tool_use",
            id=call_id,
            name=name,
            input=arguments,
        ),
    ]


def _text_tool_response(content: str) -> ToolResponse:
    return ToolResponse(content=[TextBlock(type="text", text=content)])


def list_directory_tool(path: str, max_entries: int = 50) -> ToolResponse:
    """List directory entries with a compact type marker."""

    return _text_tool_response(list_directory(path=path, max_entries=max_entries))


def list_text_files_tool(
    path: str,
    recursive: bool = True,
    max_entries: int = 200,
) -> ToolResponse:
    """List text-like files under a directory for exploration tasks."""

    return _text_tool_response(
        list_text_files(
            path=path,
            recursive=recursive,
            max_entries=max_entries,
        )
    )


def read_text_file_tool(path: str, max_chars: int = 6000) -> ToolResponse:
    """Read text file content with optional truncation."""

    return _text_tool_response(read_text_file(path=path, max_chars=max_chars))


def keyword_hits_tool(text: str, keywords_csv: str) -> ToolResponse:
    """Count occurrences for comma-separated keywords."""

    return _text_tool_response(keyword_hits(text=text, keywords_csv=keywords_csv))


def csv_head_tool(path: str, rows: int = 5) -> ToolResponse:
    """Return first N rows from CSV file for quick inspection."""

    return _text_tool_response(csv_head(path=path, rows=rows))


def build_toolkit(*tool_functions: Any) -> Toolkit:
    """Register tool functions in a fresh toolkit."""

    toolkit = Toolkit()
    for tool_function in tool_functions:
        toolkit.register_tool_function(tool_function, namesake_strategy="override")
    return toolkit


def build_agent(
    *,
    name: str,
    sys_prompt: str,
    responses: Sequence[str | Sequence[dict[str, Any]]],
    toolkit: Toolkit | None = None,
    max_iters: int = 4,
) -> ReActAgent:
    """Create a deterministic ReAct agent with lightweight memory."""

    return ReActAgent(
        name=name,
        sys_prompt=sys_prompt,
        model=ScriptedChatModel(responses=responses),
        formatter=PassthroughFormatter(),
        memory=InMemoryMemory(),
        toolkit=toolkit,
        max_iters=max_iters,
    )


def _to_jsonable(value: Any) -> Any:
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(k): _to_jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [_to_jsonable(v) for v in value]
    if hasattr(value, "model_dump"):
        return _to_jsonable(value.model_dump(mode="json"))
    if hasattr(value, "__dict__"):
        return _to_jsonable(vars(value))
    return str(value)


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(_to_jsonable(payload), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(_to_jsonable(row), ensure_ascii=False) + "\n")


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _normalize_agentscope_message(msg: Msg) -> dict[str, Any]:
    if msg.has_content_blocks("tool_use"):
        message_type = "ToolCallRequestEvent"
        content: Any = list(msg.get_content_blocks("tool_use"))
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


def _build_transcript(rows: list[dict[str, Any]]) -> str:
    chunks: list[str] = []
    for row in rows:
        chunks.append(f"## {row['source']} ({row['message_type']})")
        if isinstance(row["content"], str):
            chunks.append(row["content"])
        else:
            chunks.append(
                "```json\n"
                + json.dumps(row["content"], indent=2, ensure_ascii=False)
                + "\n```"
            )
        chunks.append("")
    return "\n".join(chunks).strip() + "\n"


def last_text_message(rows: list[dict[str, Any]]) -> str:
    for row in reversed(rows):
        if row["message_type"] == "TextMessage":
            return str(row["content"])
    return ""


async def run_and_export_agentscope_example(
    *,
    example_id: str,
    task: str,
    agents: list[ReActAgent],
    coroutine: Any,
    metadata: dict[str, Any] | None = None,
    extra_files: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Capture printed events from AgentScope and export AutoGen-like files."""

    rows: list[dict[str, Any]] = [
        {
            "message_type": "TextMessage",
            "source": "user",
            "content": task,
        }
    ]
    captured_messages: list[Msg] = []
    holder: dict[str, Any] = {}

    async def runner() -> Any:
        holder["result"] = await coroutine
        return holder["result"]

    started = time.perf_counter()
    async for msg, is_last in stream_printing_messages(agents, runner()):
        if is_last:
            captured_messages.append(deepcopy(msg))
            rows.append(_normalize_agentscope_message(msg))
    elapsed_s = round(time.perf_counter() - started, 4)

    out_dir = OUTPUTS_ROOT / "agentscope" / example_id
    out_dir.mkdir(parents=True, exist_ok=True)

    final_output = last_text_message(rows)
    tool_rows = [row for row in rows if "ToolCall" in row["message_type"]]

    write_json(
        out_dir / "run_metadata.json",
        {
            "example_id": example_id,
            "task": task,
            "timestamp_utc": datetime.now(timezone.utc).isoformat(),
            "elapsed_seconds": elapsed_s,
            "message_count": len(rows),
            **(metadata or {}),
        },
    )
    write_text(out_dir / "input_text.txt", task)
    write_text(out_dir / "example_output.txt", final_output)
    write_text(out_dir / "transcript.md", _build_transcript(rows))
    write_json(
        out_dir / "result.json",
        {
            "final_message": rows[-1] if rows else {},
            "all_messages": rows,
        },
    )
    write_jsonl(out_dir / "tool_calls.jsonl", tool_rows)

    for filename, payload in (extra_files or {}).items():
        target = out_dir / filename
        if isinstance(payload, str):
            write_text(target, payload)
        else:
            write_json(target, payload)

    return {
        "output_dir": str(out_dir),
        "captured_messages": captured_messages,
        "final_output": final_output,
        "elapsed_seconds": elapsed_s,
    }


def copy_autogen_reference_outputs(example_ids: Sequence[str]) -> list[dict[str, Any]]:
    """Copy selected AutoGen expected outputs into the comparison folder."""

    copied: list[dict[str, Any]] = []
    for example_id in example_ids:
        src = AUTOGEN_SAMPLES / example_id
        dst = OUTPUTS_ROOT / "autogen" / example_id
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        copied.append(
            {
                "example_id": example_id,
                "source_dir": str(src),
                "target_dir": str(dst),
            }
        )
    return copied
