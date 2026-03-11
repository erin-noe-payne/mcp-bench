"""Condition B (Nested): Hierarchical Docs + Curl.

The LLM starts with an index document listing sub-APIs. It has two tools:
  1. read_doc(name) — fetch a sub-API doc page
  2. bash(command)  — execute curl commands

This tests whether hierarchical documentation (read index → pick sub-API →
read detail → curl) works as well as structured MCP tool calls.
"""

import asyncio
import json
import logging
import time
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple

from llm.provider import LLMProvider
import config.config_loader as config_loader

logger = logging.getLogger(__name__)

DOCS_DIR = Path(__file__).parent.parent / "docs"


class NestedDocsCurlExecutor:
    """Executor that uses hierarchical docs + curl instead of MCP tool calls."""

    def __init__(
        self,
        llm_provider: LLMProvider,
        docs_dir: Optional[Path] = None,
    ) -> None:
        self.llm = llm_provider
        self.docs_dir = docs_dir or DOCS_DIR
        self.index_content = (self.docs_dir / "index.md").read_text(encoding="utf-8")

        # Available doc pages (discovered from directory)
        self.available_docs = {
            p.stem: p for p in self.docs_dir.glob("*.md") if p.stem != "index"
        }

        self.execution_results: List[Dict[str, Any]] = []
        self.accumulated_information = ""
        self.accumulated_information_uncompressed = ""
        self.docs_fetched: Dict[str, str] = {}  # Track which docs were read

        self._total_planned_tools = 0
        self._valid_planned_tools = 0
        self.total_output_tokens = 0
        self.total_prompt_tokens = 0
        self.total_tokens = 0

    # ------------------------------------------------------------------
    # Public entry point
    # ------------------------------------------------------------------

    async def execute(self, task: str) -> Dict[str, Any]:
        logger.info(f"[NestedDocs] Starting execution for: \"{task[:100]}...\"")

        max_rounds = config_loader.get_max_execution_rounds()
        round_num = 0

        for round_num in range(1, max_rounds + 1):
            logger.info(f"--- [NestedDocs] Round {round_num}/{max_rounds} ---")

            should_continue, reasoning, planned_actions = await self._plan(task, round_num)
            logger.info(f"Decision: {'CONTINUE' if should_continue else 'STOP'}. {reasoning[:200]}")

            if not should_continue or not planned_actions:
                break

            results = await self._execute_actions(planned_actions, round_num)
            await self._update_state(results, round_num)

        solution = await self._synthesize(task, len(self.execution_results))
        logger.info("[NestedDocs] Execution finished.")

        return {
            "solution": solution,
            "total_rounds": round_num,
            "execution_results": self.execution_results,
            "planning_json_compliance": (
                (self._valid_planned_tools / self._total_planned_tools)
                if self._total_planned_tools > 0 else 1.0
            ),
            "accumulated_information": self.accumulated_information,
            "accumulated_information_uncompressed": self.accumulated_information_uncompressed,
            "total_output_tokens": self.total_output_tokens,
            "total_prompt_tokens": self.total_prompt_tokens,
            "total_tokens": self.total_tokens,
            "docs_fetched": list(self.docs_fetched.keys()),
            "available_tools": {
                "bash:run_command": {
                    "name": "run_command", "server": "bash",
                    "description": "Execute a shell command (e.g. curl).",
                    "input_schema": {"type": "object", "properties": {"command": {"type": "string"}}, "required": ["command"]},
                },
                "docs:read_doc": {
                    "name": "read_doc", "server": "docs",
                    "description": "Fetch a sub-API documentation page by name.",
                    "input_schema": {"type": "object", "properties": {"name": {"type": "string"}}, "required": ["name"]},
                },
            },
        }

    # ------------------------------------------------------------------
    # Planning
    # ------------------------------------------------------------------

    def _build_planning_prompt(self, task: str, round_num: int) -> str:
        docs_already_read = ""
        if self.docs_fetched:
            docs_already_read = "\nDOCS ALREADY READ:\n" + "\n".join(
                f"- {name}" for name in self.docs_fetched
            )

        execution_summary = ""
        if self.execution_results:
            execution_summary = (
                f"\nACCUMULATED INFORMATION:\n"
                f"{self.accumulated_information[-20000:]}\n"  # Last 20K chars
            )
        else:
            execution_summary = "\nThis is the first round - no previous results."

        return f"""You have two tools:

1. **read_doc(name)** — Fetch a sub-API documentation page. Available pages: {', '.join(sorted(self.available_docs.keys()))}
2. **bash(command)** — Run a shell command (typically curl). Always include `-s` and `api_key=DEMO_KEY`.

Start by reading the API index to understand what's available, then read specific sub-API docs before making curl calls.

API INDEX:
{self.index_content}
{docs_already_read}

TASK: "{task}"
ROUND: {round_num}
{execution_summary}

Plan your next actions. You can mix read_doc and bash calls in the same round.
All actions in this round execute in PARALLEL, so don't plan a curl that depends on a doc you're reading in the same round.

Return JSON:
{{
    "reasoning": "...",
    "should_continue": true/false,
    "planned_tools": [
        {{"tool": "read_doc", "parameters": {{"name": "asteroids"}}}},
        {{"tool": "bash", "parameters": {{"command": "curl -s 'https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY'"}}}}
    ]
}}

If done, set should_continue=false and planned_tools=[].
Return ONLY the JSON."""

    async def _plan(self, task: str, round_num: int) -> Tuple[bool, str, List[Dict]]:
        prompt = self._build_planning_prompt(task, round_num)
        system = f"You are a strategic API-calling agent for Round {round_num}. Plan read_doc and curl actions."

        for attempt in range(3):
            try:
                resp = await self.llm.get_completion(system, prompt, config_loader.get_planning_tokens(), return_usage=True)
                if isinstance(resp, tuple):
                    text, usage = resp
                    if usage:
                        self.total_output_tokens += usage.get("completion_tokens", 0)
                        self.total_prompt_tokens += usage.get("prompt_tokens", 0)
                        self.total_tokens += usage.get("total_tokens", 0)
                else:
                    text = resp

                result = self.llm.clean_and_parse_json(text)
                if isinstance(result, dict) and "should_continue" in result:
                    actions = []
                    for p in result.get("planned_tools", []):
                        self._total_planned_tools += 1
                        tool = p.get("tool", "")
                        if tool in ("read_doc", "bash") and p.get("parameters"):
                            self._valid_planned_tools += 1
                            actions.append(p)
                    return result["should_continue"], result.get("reasoning", ""), actions

            except Exception as e:
                logger.warning(f"Planning attempt {attempt+1}/3 failed: {e}")
                if attempt < 2:
                    await asyncio.sleep(2 ** attempt)

        return False, "All planning attempts failed", []

    # ------------------------------------------------------------------
    # Execution
    # ------------------------------------------------------------------

    async def _execute_actions(self, actions: List[Dict], round_num: int) -> List[Dict]:
        async def run_one(action: Dict) -> Dict:
            tool = action["tool"]
            params = action.get("parameters", {})

            if tool == "read_doc":
                return await self._exec_read_doc(params, round_num)
            elif tool == "bash":
                return await self._exec_bash(params, round_num)
            else:
                return {"tool": tool, "server": tool, "parameters": params,
                        "round_num": round_num, "error": f"Unknown tool: {tool}", "success": False}

        results = await asyncio.gather(*[run_one(a) for a in actions])
        return list(results)

    async def _exec_read_doc(self, params: Dict, round_num: int) -> Dict:
        name = params.get("name", "")
        if name in self.docs_fetched:
            return {"tool": "read_doc", "server": "docs", "parameters": params,
                    "round_num": round_num, "result": f"[Already read — see previous rounds]",
                    "success": True}

        path = self.available_docs.get(name)
        if not path or not path.exists():
            return {"tool": "read_doc", "server": "docs", "parameters": params,
                    "round_num": round_num,
                    "error": f"Doc '{name}' not found. Available: {', '.join(sorted(self.available_docs.keys()))}",
                    "success": False}

        content = path.read_text(encoding="utf-8")
        self.docs_fetched[name] = content
        logger.info(f"  read_doc({name}): {len(content)} chars")
        return {"tool": "read_doc", "server": "docs", "parameters": params,
                "round_num": round_num, "result": content, "success": True}

    async def _exec_bash(self, params: Dict, round_num: int) -> Dict:
        command = params.get("command", "")
        if not command:
            return {"tool": "bash", "server": "bash", "parameters": params,
                    "round_num": round_num, "error": "Empty command", "success": False}

        logger.info(f"  bash: {command[:120]}...")
        start = time.time()
        try:
            proc = await asyncio.wait_for(
                asyncio.create_subprocess_shell(
                    command, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
                ), timeout=30,
            )
            stdout, stderr = await proc.communicate()
            elapsed = time.time() - start
            output = stdout.decode("utf-8", errors="replace")

            if proc.returncode != 0:
                return {"tool": "bash", "server": "bash", "parameters": params,
                        "round_num": round_num,
                        "error": f"Exit {proc.returncode}: {output[:1000]} {stderr.decode()[:500]}",
                        "success": False}

            return {"tool": "bash", "server": "bash", "parameters": params,
                    "round_num": round_num, "result": output[:4000], "success": True}

        except asyncio.TimeoutError:
            return {"tool": "bash", "server": "bash", "parameters": params,
                    "round_num": round_num, "error": "Timeout (30s)", "success": False}
        except Exception as e:
            return {"tool": "bash", "server": "bash", "parameters": params,
                    "round_num": round_num, "error": str(e), "success": False}

    # ------------------------------------------------------------------
    # State & synthesis (same as flat executor)
    # ------------------------------------------------------------------

    async def _update_state(self, results: List[Dict], round_num: int) -> None:
        summary = f"\n\n--- Round {round_num} ---\n"
        for r in results:
            tool = r["tool"]
            if tool == "read_doc":
                name = r["parameters"].get("name", "?")
                if r["success"]:
                    # Summarize doc content, don't dump full text into accumulator
                    content = r["result"]
                    if content.startswith("[Already read"):
                        summary += f"read_doc({name}): already loaded.\n"
                    else:
                        summary += f"read_doc({name}): loaded {len(content)} chars of documentation.\n"
                        # Include first 500 chars as preview
                        summary += f"  Preview: {content[:500]}...\n"
                else:
                    summary += f"read_doc({name}): FAILED — {r['error']}\n"
            else:
                cmd = r["parameters"].get("command", "?")[:120]
                if r["success"]:
                    summary += f"curl `{cmd}`: {r['result'][:1500]}\n"
                else:
                    summary += f"curl `{cmd}`: FAILED — {r['error'][:500]}\n"

        self.accumulated_information += summary
        self.accumulated_information_uncompressed += summary
        self.execution_results.extend(results)

    async def _synthesize(self, task: str, total_executions: int) -> str:
        prompt = f"""ORIGINAL TASK: "{task}"
Completed {total_executions} actions across multiple rounds.

ACCUMULATED RESULTS:
{self.accumulated_information[-25000:]}

Provide a comprehensive answer that directly addresses the user's request.
Synthesize all findings clearly."""

        for attempt in range(3):
            try:
                resp = await self.llm.get_completion(
                    "Synthesize API results into a clear answer.",
                    prompt, config_loader.get_planning_tokens(), return_usage=True,
                )
                if isinstance(resp, tuple):
                    text, usage = resp
                    if usage:
                        self.total_output_tokens += usage.get("completion_tokens", 0)
                        self.total_prompt_tokens += usage.get("prompt_tokens", 0)
                        self.total_tokens += usage.get("total_tokens", 0)
                else:
                    text = resp
                return text
            except Exception as e:
                if attempt == 2:
                    return f"Synthesis failed: {e}"
        return "Synthesis failed"
