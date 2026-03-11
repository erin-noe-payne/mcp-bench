#!/usr/bin/env python3
"""MCP vs Nested Docs+Curl — NASA API Evaluation.

Runs the same 20 tasks through two conditions:
  A) MCP tool calls (21 NASA tools via STDIO server)
  B) Hierarchical docs + curl (index.md → sub-API pages → bash/curl)

Requirements:
  - Run from the mcp-bench repo root (needs agent/, llm/, mcp_modules/, etc.)
  - OPENAI_API_KEY and OPENAI_BASE_URL set (or any OpenAI-compatible endpoint)
  - NASA MCP server installed: uv pip install -e mcp_servers/nasa-mcp

Usage:
  # Both conditions:
  python mcp-vs-docs-eval/src/run_eval.py

  # Single condition:
  python mcp-vs-docs-eval/src/run_eval.py --condition a
  python mcp-vs-docs-eval/src/run_eval.py --condition b

  # Skip the LLM judge (faster, execution metrics only):
  python mcp-vs-docs-eval/src/run_eval.py --skip-judge

  # Use a different model:
  python mcp-vs-docs-eval/src/run_eval.py --model gpt-4o
"""

import asyncio
import json
import logging
import os
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────
EVAL_DIR = Path(__file__).parent.parent          # mcp-vs-docs-eval/
PROJECT_ROOT = EVAL_DIR.parent                    # mcp-bench/
TASKS_FILE = EVAL_DIR / "tasks" / "nasa_tasks.json"
DOCS_DIR = EVAL_DIR / "docs"
OUTPUTS_DIR = EVAL_DIR / "outputs"

sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(EVAL_DIR / "src"))

from openai import AsyncOpenAI
from llm.provider import LLMProvider
import config.config_loader as config_loader

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger("eval")


# ── LLM Provider ──────────────────────────────────────────────────────

def create_provider(model: str) -> LLMProvider:
    """Create an LLM provider from OPENAI_API_KEY + OPENAI_BASE_URL."""
    key = os.environ.get("OPENAI_API_KEY")
    base = os.environ.get("OPENAI_BASE_URL")
    if not key:
        raise RuntimeError("Set OPENAI_API_KEY (any OpenAI-compatible provider)")
    client = AsyncOpenAI(api_key=key, base_url=base)
    return LLMProvider(client, model, "openai")


# ── Task Loading ──────────────────────────────────────────────────────

def load_tasks(max_tasks: int = 20) -> list:
    with open(TASKS_FILE) as f:
        tasks = json.load(f)
    return tasks[:max_tasks]


# ── Condition A: MCP Tool Calls ──────────────────────────────────────

async def run_condition_a(tasks: list, provider: LLMProvider) -> list:
    from agent.executor import TaskExecutor
    from mcp_modules.server_manager_persistent import PersistentMultiServerManager

    logger.info("=" * 60)
    logger.info("CONDITION A: MCP Tool Calls (21 NASA tools)")
    logger.info("=" * 60)

    venv_python = shutil.which("python") or shutil.which("python3")
    server_configs = [{
        "name": "NASA Data",
        "command": [venv_python, "main.py"],
        "env": {"NASA_API_KEY": os.environ.get("NASA_API_KEY", "DEMO_KEY")},
        "cwd": "mcp_servers/nasa-mcp",
    }]

    results = []
    for task in tasks:
        tid = task["task_id"]
        desc = task.get("fuzzy_description", task["task_description"])
        logger.info(f"\n--- {tid} ---")

        mgr = None
        start = time.time()
        try:
            mgr = PersistentMultiServerManager(server_configs, filter_problematic_tools=True)
            await mgr.connect_all_servers()
            executor = TaskExecutor(provider, mgr, concurrent_summarization=True)
            result = await asyncio.wait_for(executor.execute(desc), timeout=900)
            elapsed = time.time() - start
            results.append({
                "task_id": tid, "condition": "A", "status": "success",
                "result": result, "execution_time": elapsed, "task_description": desc,
            })
            logger.info(f"{tid} OK in {elapsed:.0f}s")
        except Exception as e:
            elapsed = time.time() - start
            logger.error(f"{tid} FAILED: {e}")
            results.append({
                "task_id": tid, "condition": "A", "status": "failed",
                "error": str(e), "execution_time": elapsed, "task_description": desc,
            })
        finally:
            if mgr:
                try:
                    await mgr.close_all_connections()
                except Exception:
                    pass

    return results


# ── Condition B: Nested Docs + Curl ──────────────────────────────────

async def run_condition_b(tasks: list, provider: LLMProvider) -> list:
    from executor_nested_docs import NestedDocsCurlExecutor

    logger.info("=" * 60)
    logger.info("CONDITION B: Nested Docs + Curl")
    logger.info("=" * 60)

    results = []
    for task in tasks:
        tid = task["task_id"]
        desc = task.get("fuzzy_description", task["task_description"])
        logger.info(f"\n--- {tid} ---")

        start = time.time()
        try:
            executor = NestedDocsCurlExecutor(provider, docs_dir=DOCS_DIR)
            result = await asyncio.wait_for(executor.execute(desc), timeout=900)
            elapsed = time.time() - start
            results.append({
                "task_id": tid, "condition": "B", "status": "success",
                "result": result, "execution_time": elapsed, "task_description": desc,
            })
            logger.info(f"{tid} OK in {elapsed:.0f}s, docs={result.get('docs_fetched')}")
        except Exception as e:
            elapsed = time.time() - start
            logger.error(f"{tid} FAILED: {e}")
            results.append({
                "task_id": tid, "condition": "B", "status": "failed",
                "error": str(e), "execution_time": elapsed, "task_description": desc,
            })

    return results


# ── Judge ─────────────────────────────────────────────────────────────

async def run_judge(results: list, judge_provider: LLMProvider) -> list:
    from benchmark.evaluator import TaskEvaluator

    evaluated = []
    for r in results:
        if r["status"] != "success":
            r["evaluation"] = None
            evaluated.append(r)
            continue
        try:
            ev = TaskEvaluator(judge_provider, enable_judge_stability=False)
            res = r["result"]
            evaluation = await ev.evaluate(
                task=r["task_description"],
                execution_results=res.get("execution_results", []),
                final_solution=res.get("solution", ""),
                total_rounds=res.get("total_rounds", 0),
                available_tools=res.get("available_tools", {}),
                planning_json_compliance=res.get("planning_json_compliance", 1.0),
                accumulated_information=res.get("accumulated_information_uncompressed", ""),
            )
            r["evaluation"] = evaluation
        except Exception as e:
            logger.error(f"Judge failed for {r['task_id']}: {e}")
            r["evaluation"] = {"error": str(e)}
        evaluated.append(r)
    return evaluated


# ── Summary ───────────────────────────────────────────────────────────

def print_summary(label: str, results: list):
    success = sum(1 for r in results if r["status"] == "success")
    tokens = sum(
        r.get("result", {}).get("total_tokens", 0)
        for r in results if r["status"] == "success"
    )
    times = [r["execution_time"] for r in results]
    avg_time = sum(times) / len(times) if times else 0
    calls = sum(
        len(r.get("result", {}).get("execution_results", []))
        for r in results if r["status"] == "success"
    )
    logger.info(
        f"{label}: {success}/{len(results)} succeeded | "
        f"{tokens:,} tokens | {avg_time:.0f}s avg | {calls} total calls"
    )


# ── Main ──────────────────────────────────────────────────────────────

async def main():
    import argparse
    p = argparse.ArgumentParser(description="MCP vs Nested Docs+Curl — NASA API Eval")
    p.add_argument("--condition", choices=["a", "b", "both"], default="both")
    p.add_argument("--model", default="claude-sonnet-4")
    p.add_argument("--judge-model", default="o4-mini")
    p.add_argument("--skip-judge", action="store_true")
    p.add_argument("--max-tasks", type=int, default=20)
    args = p.parse_args()

    tasks = load_tasks(args.max_tasks)
    logger.info(f"Loaded {len(tasks)} tasks | model={args.model} | condition={args.condition}")

    provider = create_provider(args.model)
    results_a, results_b = [], []

    if args.condition in ("a", "both"):
        results_a = await run_condition_a(tasks, provider)
    if args.condition in ("b", "both"):
        results_b = await run_condition_b(tasks, provider)

    if not args.skip_judge and (results_a or results_b):
        judge = create_provider(args.judge_model)
        if results_a:
            logger.info("Running judge on Condition A...")
            results_a = await run_judge(results_a, judge)
        if results_b:
            logger.info("Running judge on Condition B...")
            results_b = await run_judge(results_b, judge)

    # Save
    OUTPUTS_DIR.mkdir(exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")

    def sanitize(obj):
        if isinstance(obj, dict):
            return {k: sanitize(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [sanitize(v) for v in obj]
        if isinstance(obj, (str, int, float, bool, type(None))):
            return obj
        return str(obj)

    out = sanitize({"condition_a": results_a, "condition_b": results_b, "config": vars(args)})
    path = OUTPUTS_DIR / f"eval_{ts}.json"
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
    logger.info(f"Results saved to {path}")

    # Print comparison
    if results_a:
        print_summary("A (MCP)", results_a)
    if results_b:
        print_summary("B (Nested Docs)", results_b)


if __name__ == "__main__":
    asyncio.run(main())
