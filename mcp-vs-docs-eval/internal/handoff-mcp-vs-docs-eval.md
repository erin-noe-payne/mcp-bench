# Handoff: MCP Tools vs. Text Docs + Curl — Eval

## Context

We have a proposal to shift how Observe exposes APIs to LLM agents. The core architectural bet is: instead of maintaining MCP tool definitions that duplicate API specs, serve text documentation (AGENTS.md files) directly from API services and let agents use curl.

Before committing to this architecture, we need to answer one question empirically:

**Does the delivery mechanism matter? Can an LLM use text docs + curl as effectively as structured MCP tool calls to accomplish the same tasks?**

Nobody has published a comparison of MCP tool delivery vs. equivalent text docs + curl. The existing MCP benchmarks (MCP-Bench, MCP-Universe, MCPToolBench++, MCP-Radar) all compare LLMs *within* the MCP framework — not across delivery mechanisms.

## Goal

Build and run a minimal A/B evaluation comparing:
- **Condition A**: LLM uses MCP tool calls (structured function calling)
- **Condition B**: LLM uses a markdown document with curl examples + a bash tool

Using the same tasks, same LLM, same judge. Measure success rate, step count, and token cost.

## Foundation: MCP-Bench

Build on **[MCP-Bench](https://github.com/Accenture/mcp-bench)** (Accenture, 454 stars, NeurIPS 2025 workshop). It provides:
- 28 MCP servers wrapping real public APIs
- Pre-written multi-step tasks with expected outcomes per server
- An LLM-as-judge evaluation pipeline (uses o4-mini as judge)
- A full execution harness: task runner, agent executor, results aggregator

Paper: https://arxiv.org/abs/2508.20453

## Pick a Test Server

Choose **one** MCP-Bench server that wraps a free, public, no-auth-required API. Good candidates:

| Server | API | Tools | Auth |
|---|---|---|---|
| **Wikipedia** | Wikipedia REST API | Search, get article, get summary | None |
| **Weather** | Open weather API | Current weather, forecast | None |
| **NASA** | NASA Open Data API | APOD, Mars rover photos, etc. | Free key (30s signup) |
| **National Parks** | NPS API | Park info, alerts, activities | Free key |
| **Math** | Local computation | Calculator, conversions | None |

Wikipedia or NASA are the best choices — real network API, multiple tools, interesting multi-step tasks already in MCP-Bench.

## Steps

### 1. Set up MCP-Bench

Clone `Accenture/mcp-bench`. Follow install instructions. Verify the chosen server connects (`python ./utils/collect_mcp_info.py`). Get the free API key if needed.

### 2. Run Condition A (MCP baseline)

Run MCP-Bench normally against the chosen server with one LLM model. Use the tasks already provided in `tasks/mcpbench_tasks_single_runner_format.json` — filter to only the tasks for your chosen server.

Record:
- Task success rate (from the judge)
- Number of tool calls per task
- Total tokens consumed per task (if available from the harness, otherwise estimate from model provider logs)

### 3. Extract tool definitions

Connect to the chosen MCP server and call `tools/list`. This returns the exact tool names, descriptions, and JSON parameter schemas the LLM sees in Condition A. Save this output — it's the source material for the doc.

### 4. Write the equivalent markdown document

Convert the tool definitions into a single markdown document. For each tool:

```
## [Tool Name]

[Description — use the exact text from the MCP tool description]

### Parameters

- `param_name` (type, required/optional): [description from schema]
  - Default: [value if any]
  - Allowed values: [enum values if any]

### Example

```bash
curl -X GET "https://api.example.com/endpoint?param=value" \
  -H "Authorization: Bearer $API_KEY"
```

### Example Response

```json
{ ... }
```
```

Rules for the document:
- Use the **exact same descriptions** from the MCP tool definitions. Don't improve them or add extra guidance. The test is about delivery mechanism, not content quality.
- Include real, working curl examples against the actual API.
- Include one example response per tool so the LLM knows what to expect.
- Put all tools in one flat document (not hierarchical — that's a separate condition if you get to it).

### 5. Run Condition B (docs + curl)

This requires modifying the MCP-Bench execution to use a different tool setup:
- Instead of connecting to the MCP server, provide the markdown document in the system prompt (or as an initial user message).
- Give the LLM a single `bash` tool that can execute arbitrary shell commands (curl).
- Use the exact same task prompts from Condition A.
- Use the same judge model and evaluation criteria.

The simplest implementation: fork MCP-Bench's `agent/executor.py` and create a variant that:
1. Loads the markdown doc instead of connecting to an MCP server
2. Replaces the MCP tool list with a single bash/shell tool
3. Keeps everything else identical (task prompts, judge, scoring)

### 6. Compare results

For each task, compare A vs B on:

| Metric | Why |
|---|---|
| Task success (pass/fail from judge) | Core question: does it work? |
| Number of tool calls / curl commands | Execution overhead |
| Total tokens consumed | Cost of embedding docs in context vs. tool schemas |
| Error recovery | Did the LLM self-correct when curl returned an error? |

### 7. Interpret

- **If B ≈ A**: Delivery mechanism doesn't matter. The content (descriptions, schemas) is what matters, not whether it arrives as a tool definition or a text document. This validates the proposal to shift to docs-from-code.
- **If B is significantly worse than A**: The structured tool interface (schema validation, typed parameters, formatted responses) adds real value beyond the descriptions. The team should still generate tool definitions from code, but should generate *MCP tools*, not just markdown docs.

Note what specifically fails in Condition B — is it parameter formatting? Error handling? Tool selection? The failure mode matters more than the aggregate score.

## Optional: Condition C (hierarchical docs)

If you have time after A and B, test progressive disclosure:
- Split the flat document into a root doc (lists tools with one-line descriptions and links) and per-tool docs (full details + curl).
- Give the LLM a `fetch_url` tool (to retrieve docs) + `bash` (to execute curl).
- LLM starts with only the root URL.
- Run the same tasks.

This tests whether hierarchical navigation adds meaningful overhead. It's less important than A vs. B but is the secondary question from the proposal.

## Out of Scope

- **Auth**: Use hardcoded tokens / API keys. Auth is a separate workstream.
- **Your own Observe APIs**: This test is deliberately decoupled from internal services. Any public API works.
- **Multiple LLMs**: One model is enough. Pick whatever MCP-Bench defaults to, or use Claude Sonnet.
- **Statistical significance**: This is a directional signal, not a paper. 5-10 tasks per condition is fine.

## Deliverables

1. Condition A results (success rate, calls, tokens per task)
2. Condition B results (same metrics)
3. The markdown document you wrote (so others can review content equivalence)
4. A short summary: does the delivery mechanism matter, and what specifically failed or succeeded in the docs approach?
