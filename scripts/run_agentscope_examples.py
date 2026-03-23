from __future__ import annotations

import asyncio
import importlib.util
import json
from pathlib import Path


COMPARISON_ROOT = Path(__file__).resolve().parents[1]
EXAMPLES_DIR = COMPARISON_ROOT / "agentscope_equivalents"

EXAMPLE_FILES = [
    "01_basic_agent_chat.py",
    "02_tools_file_explorer.py",
    "04_multi_agent_handoff.py",
    "05_planner_executor.py",
    "06_reflection_loop.py",
    "09_human_in_the_loop.py",
]


def _load_module(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Could not load module from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


async def main() -> None:
    results = []
    for file_name in EXAMPLE_FILES:
        module = _load_module(EXAMPLES_DIR / file_name)
        result = await module.main()
        results.append(
            {
                "example_file": file_name,
                "output_dir": result["output_dir"],
                "final_output": result["final_output"],
                "elapsed_seconds": result["elapsed_seconds"],
            }
        )

    report_path = COMPARISON_ROOT / "outputs" / "agentscope_run_report.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(results, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


if __name__ == "__main__":
    asyncio.run(main())
