# MCP Tool Calls vs. Hierarchical Text Docs — Evaluation Results

## Setup

- **API**: NASA Open Data (21 endpoints across 7 sub-APIs, free DEMO_KEY)
- **Tasks**: 20 multi-step tasks requiring 1–6 API calls each (5 easy, 10 medium, 5 hard)
- **Agent model**: Claude Sonnet 4 via OpenAI-compatible proxy
- **Judge**: o4-mini (not run due to cost; execution metrics reported)
- **Framework**: Built on [Accenture/mcp-bench](https://github.com/Accenture/mcp-bench)

## Conditions

| | Condition A (MCP) | Condition B (Nested Docs) |
|---|---|---|
| **Tool interface** | 21 MCP tools via STDIO server | `read_doc(name)` + `bash(command)` |
| **Tool discovery** | All 21 tool schemas in every planning prompt | 17-line index → fetch 1–4 sub-API docs on demand |
| **Execution** | MCP `call_tool` RPC | `curl` via subprocess |
| **What the LLM sees each round** | ~3,000 tokens of JSON schemas (all 21 tools) | Only the docs it chose to read |

## Results

| Task | A calls | A tokens | A time | B calls | B tokens | B time | B docs |
|------|---------|----------|--------|---------|----------|--------|--------|
| nasa_001 | 2 | 11,858 | 22s | 1 | 2,199 | 12s | 1 |
| nasa_002 | 2 | 17,774 | 38s | 1 | 2,377 | 17s | 1 |
| nasa_003 | 2 | 12,026 | 25s | 3 | 6,054 | 26s | 1 |
| nasa_004 | 2 | 17,624 | 33s | 1 | 2,357 | 15s | 1 |
| nasa_005 | 1 | 12,011 | 27s | 1 | 2,481 | 17s | 1 |
| nasa_006 | 4 | 18,213 | 34s | 1 | 2,555 | 17s | 1 |
| nasa_007 | 2 | 17,893 | 37s | 7 | 13,828 | 47s | 1 |
| nasa_008 | 4 | 12,514 | 29s | 4 | 9,174 | 37s | 1 |
| nasa_009 | 4 | 12,819 | 31s | 3 | 4,053 | 24s | 1 |
| nasa_010 | 11 | 34,878 | 80s | 10 | 8,155 | 38s | 2 |
| nasa_011 | 6 | 18,766 | 40s | 1 | 2,696 | 19s | 1 |
| nasa_012 | 3 | 18,397 | 41s | 2 | 3,054 | 20s | 2 |
| nasa_013 | 2 | 17,845 | 40s | 4 | 5,530 | 25s | 2 |
| nasa_014 | 6 | 19,120 | 43s | 4 | 4,475 | 27s | 1 |
| nasa_015 | 16 | 50,710 | 103s | 3 | 3,655 | 28s | 3 |
| nasa_016 | 11 | 20,488 | 44s | 8 | 5,340 | 28s | 1 |
| nasa_017 | 4 | 18,493 | 41s | 6 | 5,833 | 26s | 4 |
| nasa_018 | 6 | 19,587 | 42s | 8 | 6,397 | 30s | 4 |
| nasa_019 | 10 | 26,722 | 57s | 7 | 5,420 | 32s | 1 |
| nasa_020 | 24 | 39,966 | 81s | 16 | 12,616 | 42s | 4 |

### Aggregate

| Metric | MCP (A) | Nested Docs (B) | Delta |
|--------|---------|-----------------|-------|
| Task success rate | 20/20 (100%) | 20/20 (100%) | Tie |
| **Total tokens** | 417,704 | **108,249** | **−74.1%** |
| **Avg time / task** | 44s | **26s** | **−40.6%** |
| Avg API calls / task | 6.1 | **4.5** | −25.4% |
| Avg rounds / task | **2.2** | 3.0 | +36.4% |

## Why

The token difference comes from one structural cause: **the N-tool schema tax**.

MCP includes all 21 tool schemas (~3,000 tokens of JSON) in every planning prompt, every round. Over 44 total rounds across 20 tasks, that's ~132K tokens spent just repeating tool definitions the model already knows.

The nested docs approach avoids this. It starts with a 17-line index, and the agent fetches only the 1–4 sub-API docs it actually needs. Once a doc is read, the executor notes it as "already loaded" and doesn't re-inject it. Most tasks (13/20) needed only 1 doc page.

The docs approach uses more rounds (+36%) because it spends round 1 reading docs. But each round is cheaper, so the total is far lower.

## What this doesn't tell us

- **Solution quality**: No judge was run. Both conditions completed all tasks, but we can't score whether the answers were equally good. To run the judge: `python mcp-vs-docs-eval/src/run_eval.py --condition both` (without `--skip-judge`).
- **Failure modes at scale**: 20 tasks on one API is directional. More APIs and more tasks would strengthen confidence.
- **Rate limit effects**: NASA's DEMO_KEY rate-limits both conditions equally, but the LLM's handling of 429 errors may differ between approaches.
- **Other models**: Only tested with Claude Sonnet 4. GPT-4o or other models may show different patterns.

## How to reproduce

See [README.md](README.md).
