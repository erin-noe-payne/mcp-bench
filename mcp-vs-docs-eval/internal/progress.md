# Progress: MCP Tools vs. Text Docs + Curl Eval

## Decision Log

- **Test Server**: Wikipedia — no API key needed, 2 tasks in MCP-Bench
- **Agent Model**: Claude Sonnet 4 (MCP-Bench) + GPT-4o (BFCL, τ-bench) via Shopify AI proxy
- **Judge Model**: o4-mini via Shopify AI proxy
- **uv pip workaround**: `--no-config --index-url https://pypi.org/simple/` to bypass Shopify proxy
- **Shopify AI proxy**: `https://proxy.shopify.ai/v1` with personal auth token — 354 models available

## Completed Benchmarks

### 1. MCP-Bench (Wikipedia, 2 tasks)
- [x] Condition A: MCP tool calls with Claude Sonnet 4 — both tasks succeeded
- [x] Condition B: Docs + curl with Claude Sonnet 4 — both tasks succeeded
- [x] o4-mini judge scored both conditions
- **Result**: Mixed. FC wins completeness, docs wins accuracy. Tokens roughly equal.

### 2. BFCL (1,240 tasks across 5 categories)
- [x] GPT-4o FC mode: simple_python, parallel, multiple, parallel_multiple, irrelevance
- [x] GPT-4o Prompt mode: same 5 categories
- [x] AST-based evaluation (no judge model needed)
- **Result**: Prompt mode wins every category. +4.91 avg accuracy points.

### 3. τ-bench (5 retail tasks, ~70 tools)
- [x] Tool-calling strategy (FC): 3/5 passed (60%)
- [x] ReAct strategy (text-based): 3/5 passed (60%)
- **Result**: Tie on aggregate, but different tasks succeed in each mode.

### 4. RestBench — NOT YET RUN
- Requires TMDB API key (free signup)
- Would add real REST API comparison

## Key Finding

**The delivery mechanism matters less than expected.** Text/docs-based approach is at least competitive with structured FC across all three benchmarks, and significantly better on the largest benchmark (BFCL, 1,240 tasks). The original hypothesis that structured tools add real value beyond the descriptions is not supported by the data — if anything, the text representation is more natural for current LLMs.

## All Files

| Location | File | Purpose |
|----------|------|---------|
| mcp-bench | `eval/run_eval.py` | MCP-Bench A/B orchestration |
| mcp-bench | `eval/executor_docs_curl.py` | Condition B executor |
| mcp-bench | `eval/wikipedia_api_docs.md` | API docs for Condition B |
| mcp-bench | `eval/outputs/*.json` | Raw execution + judge results |
| mcp-bench | `results.md` | Cross-benchmark analysis |
| mcp-bench | `progress.md` | This file |
| mcp-bench | `mistakes.md` | Error log (7 entries) |
| gorilla/bfcl | `result/` | BFCL FC and Prompt results |
| gorilla/bfcl | `score/` | BFCL evaluation scores |
| tau-bench | `results/` | τ-bench trajectory results |
