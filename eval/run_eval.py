"""
Tool-selection evaluation for the HR assistant.

Runs the real agent on every question in test_cases.json, records which tools
it actually called, and prints per-case results and the overall accuracy.

A case passes only if the expected tool was called and no other tool was.
Cases that fail with an API error are reported separately, never as a pass.

Usage (from the project root, with GOOGLE_API_KEY set in .env):
    python eval/run_eval.py
    python eval/run_eval.py --workers 1     # slower, for strict rate limits
"""

import argparse
import json
import os
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextvars import ContextVar
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(EVAL_DIR.parent))

# Keep evaluation runs out of the LangSmith project. Set before importing the
# agent, because load_dotenv() does not override variables that already exist.
os.environ["LANGSMITH_TRACING"] = "false"
os.environ["LANGCHAIN_TRACING_V2"] = "false"

from langchain_core.callbacks import BaseCallbackHandler  # noqa: E402
from langchain_core.tracers.context import register_configure_hook  # noqa: E402

import agent  # noqa: E402

RETRY_WAITS = (10, 20)  # seconds to wait after a rate-limit or overload error


class ToolRecorder(BaseCallbackHandler):
    """Records the name of every tool the agent calls, in order."""

    raise_error = True  # a recording failure must not look like "no tool called"

    def __init__(self):
        self.tools = []

    def on_tool_start(self, serialized, input_str, **kwargs):
        self.tools.append(serialized["name"])


# LangChain attaches the recorder held in this variable to every run. Each
# worker thread has its own value, so parallel cases do not mix.
current_recorder = ContextVar("current_recorder", default=None)
register_configure_hook(current_recorder, inheritable=True)


def run_case(case: dict) -> dict:
    """Run the agent on one case and record the tools it called."""
    for wait in (*RETRY_WAITS, None):
        recorder = ToolRecorder()
        current_recorder.set(recorder)
        try:
            agent.run_hr_assistant(case["question"], case.get("history", []))
            tools = recorder.tools
            passed = set(tools) == {case["expected_tool"]}
            return {**case, "tools": tools, "status": "PASS" if passed else "FAIL"}
        except Exception as exc:
            message = str(exc)
            temporary = any(code in message for code in ("429", "503"))
            if wait is None or not temporary:
                return {**case, "tools": [], "status": "ERROR", "error": message}
            time.sleep(wait)


def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate the agent's tool selection.")
    parser.add_argument("--workers", type=int, default=4, help="cases to run in parallel")
    args = parser.parse_args()

    cases = json.loads((EVAL_DIR / "test_cases.json").read_text(encoding="utf-8"))
    known_tools = {tool.name for tool in agent.tools}
    unknown = {case["expected_tool"] for case in cases} - known_tools
    if unknown:
        parser.error(f"test_cases.json expects tools the agent does not have: {unknown}")

    agent.agent_executor.verbose = False  # keep the report readable

    print(f"Model: {agent.llm.model} | {len(cases)} test cases\n")
    results = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        for r in pool.map(run_case, cases):
            results.append(r)
            print(f"[{r['status']:<5}] #{r['id']:<2} ({r['category']}) {r['question']}", flush=True)
            if r["status"] == "ERROR":
                print(f"         error: {r['error'][:200]}")
            else:
                print(f"         expected: {r['expected_tool']} | called: {', '.join(r['tools']) or 'no tool'}")

    print("\nBy category:")
    totals = Counter(r["category"] for r in results)
    passes = Counter(r["category"] for r in results if r["status"] == "PASS")
    for category, total in totals.items():
        print(f"  {category:<8} {passes[category]}/{total}")

    errors = sum(r["status"] == "ERROR" for r in results)
    if errors:
        print(f"\nIncomplete: {errors} case(s) hit an API error, so no accuracy is reported. Run it again.")
        return 1

    passed = sum(passes.values())
    print(f"\nTool-selection accuracy: {passed}/{len(results)} ({passed / len(results):.1%})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
