from __future__ import annotations

import json
import sys
from pathlib import Path

COMPARISON_ROOT = Path(__file__).resolve().parents[1]
if str(COMPARISON_ROOT / "agentscope_equivalents") not in sys.path:
    sys.path.insert(0, str(COMPARISON_ROOT / "agentscope_equivalents"))

from common import copy_autogen_reference_outputs
PROJECT_ROOT = COMPARISON_ROOT.parent

SCENARIOS = [
    {
        "example_id": "01_basic_agent_chat",
        "title": "Agente único",
        "autogen_source": str(PROJECT_ROOT / "AutoGen" / "examples" / "01_basic_agent_chat.py"),
        "agentscope_source": str(COMPARISON_ROOT / "agentscope_equivalents" / "01_basic_agent_chat.py"),
        "agentscope_status": "equivalente construído",
        "closest_agentscope_example": "examples/agent/react_agent/main.py",
    },
    {
        "example_id": "02_tools_file_explorer",
        "title": "Uso de ferramenta de arquivos",
        "autogen_source": str(PROJECT_ROOT / "AutoGen" / "examples" / "02_tools_file_explorer.py"),
        "agentscope_source": str(COMPARISON_ROOT / "agentscope_equivalents" / "02_tools_file_explorer.py"),
        "agentscope_status": "equivalente construído",
        "closest_agentscope_example": "examples/agent/react_agent/main.py",
    },
    {
        "example_id": "04_multi_agent_handoff",
        "title": "Handoff multiagente",
        "autogen_source": str(PROJECT_ROOT / "AutoGen" / "examples" / "04_multi_agent_handoff.py"),
        "agentscope_source": str(COMPARISON_ROOT / "agentscope_equivalents" / "04_multi_agent_handoff.py"),
        "agentscope_status": "equivalente construído",
        "closest_agentscope_example": "examples/workflows/multiagent_conversation/main.py",
    },
    {
        "example_id": "05_planner_executor",
        "title": "Planner + executor",
        "autogen_source": str(PROJECT_ROOT / "AutoGen" / "examples" / "05_planner_executor.py"),
        "agentscope_source": str(COMPARISON_ROOT / "agentscope_equivalents" / "05_planner_executor.py"),
        "agentscope_status": "equivalente construído",
        "closest_agentscope_example": "examples/workflows/multiagent_conversation/main.py",
    },
    {
        "example_id": "06_reflection_loop",
        "title": "Loop de reflexão",
        "autogen_source": str(PROJECT_ROOT / "AutoGen" / "examples" / "06_reflection_loop.py"),
        "agentscope_source": str(COMPARISON_ROOT / "agentscope_equivalents" / "06_reflection_loop.py"),
        "agentscope_status": "sem exemplo oficial equivalente; versão construída",
        "closest_agentscope_example": "não encontrado",
    },
    {
        "example_id": "09_human_in_the_loop",
        "title": "Human-in-the-loop",
        "autogen_source": str(PROJECT_ROOT / "AutoGen" / "examples" / "09_human_in_the_loop.py"),
        "agentscope_source": str(COMPARISON_ROOT / "agentscope_equivalents" / "09_human_in_the_loop.py"),
        "agentscope_status": "sem exemplo oficial equivalente; versão construída",
        "closest_agentscope_example": "não encontrado",
    },
]


def count_lines(path: Path) -> int:
    return len(path.read_text(encoding="utf-8").splitlines())


def load_output_text(path: Path) -> str:
    return path.read_text(encoding="utf-8").strip()


def load_tool_call_count(path: Path) -> int:
    if not path.exists():
        return 0
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    return len(lines)


def main() -> None:
    copied = copy_autogen_reference_outputs([scenario["example_id"] for scenario in SCENARIOS])
    copied_by_id = {item["example_id"]: item for item in copied}

    manifest = []
    for scenario in SCENARIOS:
        example_id = scenario["example_id"]
        autogen_out = COMPARISON_ROOT / "outputs" / "autogen" / example_id
        agentscope_out = COMPARISON_ROOT / "outputs" / "agentscope" / example_id

        autogen_source = Path(scenario["autogen_source"])
        agentscope_source = Path(scenario["agentscope_source"])

        manifest.append(
            {
                **scenario,
                "autogen_output_dir": str(autogen_out),
                "agentscope_output_dir": str(agentscope_out),
                "autogen_output": load_output_text(autogen_out / "example_output.txt"),
                "agentscope_output": load_output_text(agentscope_out / "example_output.txt"),
                "autogen_tool_calls": load_tool_call_count(autogen_out / "tool_calls.jsonl"),
                "agentscope_tool_calls": load_tool_call_count(agentscope_out / "tool_calls.jsonl"),
                "autogen_loc": count_lines(autogen_source),
                "agentscope_loc": count_lines(agentscope_source),
                "copied_reference": copied_by_id[example_id],
            }
        )

    manifest_path = COMPARISON_ROOT / "comparison_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
