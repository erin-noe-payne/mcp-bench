# MCP Tool Calls vs. Hierarchical Text Docs

Does an LLM agent need structured MCP tool schemas, or can it perform equally well with plain text API documentation and curl?

This evaluation compares two approaches for the same 20 tasks against NASA's 21-endpoint REST API:

- **Condition A (MCP):** 21 tools exposed via MCP STDIO server. The agent sees JSON tool schemas and calls tools by name.
- **Condition B (Nested Docs):** A hierarchical set of markdown docs (index → sub-API pages) and two tools: `read_doc(name)` and `bash(command)`. The agent reads docs on demand and constructs curl commands.

**Finding:** Nested docs used **74% fewer tokens** and were **41% faster** with identical task completion (20/20). See [results.md](results.md).

## Directory Structure

```
mcp-vs-docs-eval/
├── README.md                 # You are here
├── results.md                # Findings and per-task data
├── docs/                     # Condition B input: hierarchical API docs
│   ├── index.md              #   Root: one-line description of each sub-API
│   ├── apod.md               #   Astronomy Picture of the Day
│   ├── asteroids.md          #   Near Earth Objects (NeoWs)
│   ├── donki.md              #   Space Weather (8 endpoints)
│   ├── earth.md              #   Landsat 8 imagery
│   ├── epic.md               #   Earth Polychromatic Imaging Camera
│   ├── exoplanet.md          #   Exoplanet Archive
│   └── mars_rover.md         #   Mars Rover Photos
├── tasks/
│   └── nasa_tasks.json       # 20 benchmark tasks (5 easy, 10 medium, 5 hard)
├── src/
│   ├── run_eval.py           # Main entry point
│   └── executor_nested_docs.py  # Condition B executor
├── outputs/                  # Raw JSON results
│   ├── condition_a_mcp.json
│   └── condition_b_nested_docs.json
└── internal/                 # Process docs (not needed for reproduction)
    ├── handoff-mcp-vs-docs-eval.md
    ├── progress.md
    └── mistakes.md
```

## Prerequisites

This evaluation runs inside the [Accenture/mcp-bench](https://github.com/Accenture/mcp-bench) repo (it depends on its LLM provider, executor, and MCP modules).

```bash
git clone https://github.com/Accenture/mcp-bench.git
cd mcp-bench
```

### Python environment

```bash
uv venv .venv --python 3.12
source .venv/bin/activate

# Core dependencies
uv pip install 'mcp[cli]>=1.9.0' 'httpx>=0.28.1' 'requests>=2.28.0' \
  'pydantic>=2.10.6' 'python-dotenv>=1.0.0' 'openai' 'json_repair' pyyaml \
  'aiohttp>=3.9.0'

# NASA MCP server
uv pip install -e mcp_servers/nasa-mcp
```

> **Shopify engineers:** Add `--no-config --index-url https://pypi.org/simple/` to uv pip commands to bypass the internal proxy.

### NASA MCP server fix

The NASA server uses a `description` kwarg that newer FastMCP versions don't support. Patch it:

```python
# In mcp_servers/nasa-mcp/src/nasa_mcp/server.py, line 18:
# Change:
mcp = FastMCP("nasa-mcp", description="MCP server for querying NASA APIs")
# To:
mcp = FastMCP("nasa-mcp")
```

### API keys

```bash
# Any OpenAI-compatible endpoint (Shopify proxy, OpenRouter, Azure, etc.)
export OPENAI_API_KEY="your-key"
export OPENAI_BASE_URL="https://your-endpoint/v1"

# NASA API (DEMO_KEY works, no signup needed, but rate-limited)
export NASA_API_KEY="DEMO_KEY"
```

## Run

From the mcp-bench repo root:

```bash
# Both conditions (takes ~25 min with Sonnet 4):
python mcp-vs-docs-eval/src/run_eval.py

# Just Condition B (nested docs, ~10 min):
python mcp-vs-docs-eval/src/run_eval.py --condition b

# Just Condition A (MCP, ~15 min):
python mcp-vs-docs-eval/src/run_eval.py --condition a

# Skip the LLM judge (execution metrics only, faster):
python mcp-vs-docs-eval/src/run_eval.py --skip-judge

# Different model:
python mcp-vs-docs-eval/src/run_eval.py --model gpt-4o

# Fewer tasks (for quick testing):
python mcp-vs-docs-eval/src/run_eval.py --max-tasks 5 --skip-judge
```

Results are saved to `mcp-vs-docs-eval/outputs/`.

## Modifying the experiment

### Change the tasks

Edit `tasks/nasa_tasks.json`. Each task has:
- `task_id`: Unique identifier
- `task_description`: Detailed technical description
- `fuzzy_description`: Natural-language user request (this is what the agent sees)
- `expected_tools`: Which MCP tools the task should use

### Change the docs

Edit files in `docs/`. The index (`docs/index.md`) lists available sub-APIs. Each sub-API has its own page with endpoint documentation and curl examples.

To test a **flat doc** (no hierarchy), concatenate all docs into one file and modify `executor_nested_docs.py` to load it as a single page.

### Add a new API

1. Set up an MCP server for the API (or use an existing one from mcp-bench)
2. Write hierarchical docs in `docs/`
3. Generate tasks in `tasks/`
4. Update the server config in `src/run_eval.py` (`server_configs` in `run_condition_a`)

## Notes

- NASA's `DEMO_KEY` is rate-limited (30 req/hr per IP for some endpoints). Both conditions hit the same rate limits. For better results, get a free key at [api.nasa.gov](https://api.nasa.gov/).
- The evaluation framework depends on mcp-bench internals (`llm.provider`, `agent.executor`, `mcp_modules`, `config.config_loader`). It cannot run standalone.
- Raw result JSONs in `outputs/` contain full execution traces: every tool call, every LLM response, token counts, and timing data.
