# Local setup of this fork

> Document version v2 — 2026-12-29

This fork runs the Graphiti MCP server entirely on one machine: a local LLM, a local Korean
embedding model and FalkorDB in Docker. The upstream [README.md](README.md) describes the general
project; this file is the install order for the fork's own configuration.

## What runs

| Part | Address | Where it comes from |
|---|---|---|
| Graphiti MCP server | `127.0.0.1:8765` (HTTP) | `mcp_server/`, started by `mcp_server/run-mcp.sh` |
| FalkorDB | `127.0.0.1:6379` | Docker, started by `mcp_server/docker/run-falkordb.sh` |
| LLM | `127.0.0.1:8012/v1` | any OpenAI-compatible server that enforces `json_schema` output |
| Embeddings | `127.0.0.1:8002/v1` | any OpenAI-compatible `/v1/embeddings` server for [`nlpai-lab/KURE-v1`](https://huggingface.co/nlpai-lab/KURE-v1), 1024 dimensions, served under the model name `KURE-v1` |

The LLM and embedding servers are not in this repository. The owner's copies are in private
repositories (`local-llm-ops`, `graphiti-eval`). The model names and addresses are set in
`mcp_server/config/config-local-kure.yaml`.

## Values to replace with your own

- `mcp_server/config/config-local-kure.yaml`: `server.diagnostics_dir` (an absolute path; set it to
  `null` to turn the capture off), `llm.model`, the two `api_url` values, and `entity_types`.
  `embedder.model` is `KURE-v1`. Your embedding server must accept that exact name, or change it here.
- `VLLM_MODEL` and `VLLM_API_URL` in the environment override the LLM values without an edit.
- `mcp_server/observability/` holds optional diagnostics with absolute paths of the owner's machine.
  The server does not need it. Change `WATCH` and `WORK` in `install_execution_audit.py` before you use it.

## Install

Requirements: Linux, Docker, git, openssl, [uv](https://docs.astral.sh/uv/). The lock was checked with uv 0.12.24
and Python 3.11.

1. Get the code and its locked dependencies.

   ```sh
   git clone https://github.com/withstanding/graphiti.git
   cd graphiti/mcp_server
   uv sync --locked
   ```

2. Create the two secret files. Neither belongs in git.

   ```sh
   umask 077
   mkdir -p ~/.config/graphiti ~/.config/local-llm
   [ -e ~/.config/graphiti/falkordb.env ] || printf 'FALKORDB_PASSWORD=%s\n' "$(openssl rand -hex 32)" > ~/.config/graphiti/falkordb.env
   ```

   Put the API key of your LLM server, and nothing else, in `~/.config/local-llm/api-key`. If the
   server does not check a key, any non-empty text will do.

3. Start FalkorDB. **The script first removes a container named `graphiti-falkordb`** and creates it
   again; the data stays in the Docker volume `graphiti_falkordb_data`.

   ```sh
   bash docker/run-falkordb.sh
   docker port graphiti-falkordb   # must show 127.0.0.1 only
   ```

4. Start the LLM and embedding servers.

5. Set `server.diagnostics_dir` first (see "Values to replace"). Then start the MCP server. It has no authentication,
   so keep it on the loopback address. Without the two `SERVER__` values it listens on `127.0.0.1:8000`. The configs
   in `mcp_server/config/config-docker-*.yaml` bind `0.0.0.0`.

   ```sh
   MCP_TRANSPORT=http SERVER__HOST=127.0.0.1 SERVER__PORT=8765 ./run-mcp.sh
   ```

   To run it permanently, adapt the unit below, save it as
   `~/.config/systemd/user/graphiti-mcp.service`, then run
   `systemctl --user daemon-reload && systemctl --user enable --now graphiti-mcp.service`. Run
   `loginctl enable-linger` once, or the service stops when you log out.

   ```ini
   [Unit]
   Description=Graphiti MCP server on 127.0.0.1:8765
   After=network.target

   [Service]
   WorkingDirectory=/absolute/path/to/graphiti/mcp_server
   # run-mcp.sh calls uv by name.
   Environment=PATH=%h/.local/bin:/usr/local/bin:/usr/bin:/bin
   Environment=MCP_TRANSPORT=http
   Environment=SERVER__HOST=127.0.0.1
   Environment=SERVER__PORT=8765
   ExecStart=/absolute/path/to/graphiti/mcp_server/run-mcp.sh
   # uv reports the child's normal SIGTERM as exit 143.
   SuccessExitStatus=143
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=default.target
   ```

6. Register it with a client, for example Claude Code:

   ```sh
   claude mcp add --scope user --transport http graphiti-legal http://127.0.0.1:8765/mcp
   ```

## Check

- `docker port graphiti-falkordb` and `ss -ltn` show only loopback addresses for ports 6379 and 8765.
- The client's `get_status` tool answers without an error.
- Store one throwaway episode with `add_memory` under a test `group_id`, wait until the
  server log shows it was processed, find it with `search_nodes`, then
  delete it with `delete_episode`. Every call must name its group.

On 2026-12-29 step 1 was run in a clean checkout. Steps 2 to 6 describe the running installation; they
were not repeated from an empty machine.

## Known defects outside this guide

Found on 2026-12-29 in a clean clone. They do not affect the steps above.

- `make test` stops while it collects `server/tests`, because `make install` does not install that package. Run this
  in the repository root instead (1445 tests passed). Keep the `-k` part: without it nine tests connect to FalkorDB on
  `localhost:6379`, and in a database without a password they would write to its graph:

  ```sh
  DISABLE_NEO4J=1 DISABLE_FALKORDB=1 DISABLE_NEPTUNE=1 \
    uv run --python 3.12 --extra dev pytest tests/ \
    -m "not integration" -k "not TestFalkorDriverIntegration"
  ```

- `mcp_server/README.md` names compose files that do not exist, and `docker compose up` in `mcp_server/` starts the
  stack of the repository root (Neo4j and the REST server). The right files are `mcp_server/docker/docker-compose*.yml`.
- `mcp_server/tests/run_tests.py unit` and `integration` fail: they pass the literal text `test_*.py` to pytest.

## Data

Graph data lives only in the Docker volume and is never committed. To back it up, run `BGSAVE` in the
container, wait for it to finish, and copy `/var/lib/falkordb/data` to a private place.
