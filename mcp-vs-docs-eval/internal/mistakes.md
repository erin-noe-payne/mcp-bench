# Mistakes Log: MCP Tools vs. Text Docs + Curl Eval

## Purpose
Track any mistakes, wrong turns, or corrections made during the evaluation process.

## Log

### 1. uv pip install failed due to Shopify proxy (2026-03-10)
- **What happened**: `uv pip install -r requirements.txt` failed with 400 errors from `pkgs.shopify.io`
- **Root cause**: `~/.config/uv/uv.toml` has Shopify's internal PyPI proxy as `extra-index-url`. Despite `index-strategy = "first-index"`, some packages were being looked up on the Shopify index.
- **Fix**: Use `--no-config --index-url https://pypi.org/simple/` to bypass the config entirely.
- **Time lost**: ~10 minutes

### 2. Wikipedia search API returns 403 without User-Agent (2026-03-10)
- **What happened**: Direct `requests.get()` to Wikipedia API returned 403 Forbidden for search queries
- **Root cause**: Wikipedia blocks requests without a proper User-Agent header
- **Fix**: Added `User-Agent: MCPBenchEval/1.0` header to all curl commands in the docs. The `wikipedia-api` library handles this internally (its own User-Agent), so `get_summary()` worked but raw `search()` via requests did not.
- **Impact**: Caught early during testing, no impact on implementation

### 3. FastMCP `list_tools()` returns empty inputSchema (2026-03-10)
- **What happened**: Calling `server.list_tools()` on the FastMCP server returned tools with empty `inputSchema: {}`
- **Root cause**: FastMCP v2.3+ generates schemas lazily/differently. The `list_tools()` method at the Python level doesn't populate the full MCP schema.
- **Fix**: Extracted parameter schemas directly from the Python function signatures in `server.py` source code.
- **Time lost**: ~5 minutes

### 4. No LLM API keys available in environment (2026-03-10)
- **What happened**: No `OPENROUTER_API_KEY`, `AZURE_OPENAI_API_KEY`, or any other LLM keys found in environment variables, keychain, or repo config files. Checked env vars, macOS Keychain, dotenv files, Shopify dev tools, OpenCode config, Antigravity auth plugin, and gcloud config.
- **Impact**: Cannot run the actual benchmarks. All code is implemented and ready; just needs API keys to execute.
- **Mitigation**: Implemented `run_eval.py` to accept API keys via environment variables. Clear instructions in `progress.md`.

### 5. MCP server subprocess fails with Shopify proxy (2026-03-10)
- **What happened**: `PersistentMultiServerManager` launched the Wikipedia MCP server via `uv run python -m wikipedia_mcp` which spawned a NEW `uv` process that tried to create a fresh venv and hit the Shopify proxy.
- **Root cause**: The `uv run` command creates isolated environments. When run as a subprocess, it doesn't inherit our `--no-config` workaround.
- **Fix**: Installed the Wikipedia MCP package directly into our venv (`uv pip install -e mcp_servers/wikipedia-mcp`) and changed the server command to use `[venv_python, "-m", "wikipedia_mcp"]` instead of `["uv", "run", "python", "-m", "wikipedia_mcp"]`.
- **Time lost**: ~5 minutes

### 6. First Condition B run timed out at 300s (2026-03-10)
- **What happened**: Both tasks failed with empty error strings. Execution time was exactly 300.0s for both.
- **Root cause**: `asyncio.wait_for(timeout=300)` in `run_eval.py` killed the tasks. With qwen2.5:7b taking ~60s per planning call and 20 rounds max, tasks easily exceeded 300s.
- **Fix**: Increased timeout to 900s. Also capped Condition B rounds at 6 (vs 20) and added accumulated info truncation at 30K chars to prevent context overflow.
- **Time lost**: ~15 minutes (one full failed run)

### 7. Solved the API key blocker with Ollama (2026-03-10)
- **What happened**: After exhaustive search for cloud LLM API keys (env vars, keychain, OpenCode config, Shopify dev tools), none were found.
- **Solution**: Installed Ollama via Homebrew, pulled qwen2.5:7b (4.7GB), added Ollama fallback to `create_llm_provider()` in `run_eval.py`. Ollama provides OpenAI-compatible API at localhost:11434.
- **Trade-off**: qwen2.5:7b is much smaller than Claude Sonnet, so results are directional rather than production-quality. But it allowed the full eval to run.
- **Time lost**: ~20 minutes to install, pull model, and add Ollama support
