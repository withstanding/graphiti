# HANDOFF — graphiti fork

> Document version v23 — 2026-12-29

This repository is public. Keep host addresses, open ports, snapshot locations, incident records and anything about
the stored data out of it. The operating log up to 2026-12-27 (v22 of this file), the 2026-09-15 access-control plan
and the first version of ADR 0002 moved to the private repository `graphiti-session-sync`,
`docs/graphiti-fork-records/`. New operating records go there too.

## State

- The fork is at upstream v1.0.1 plus our MCP server changes; graphiti-core is pinned to `>=1.0.1,<1.1`
  (ADR 0006). Install order: [LOCAL_SETUP.md](LOCAL_SETUP.md). Decisions: [decisions/](decisions/).
- `upstream` is `getzep/graphiti` with push disabled. Publish only to `origin`.
- Every tool call must name its group (ADR 0006).

## Known limits

- `add_memory` answers "queued" for a malformed group name and drops the episode later; `clear_graph` creates an empty
  graph for it. Check the name with `validate_group_id` first.
- A failed episode is logged and dropped by the queue.
- About three in ten ended facts stay open (ADR 0006).

## Next steps (optional)

- Refuse a malformed group name in `add_memory`.
- Set the `graphiti_core.driver.falkordb_driver` logger to WARNING.
- Raise the pillow lock when a fixed release exists (none on 2026-12-27).
- Replace meteorjson with a fixed orjson or another library before 2027-05-31, when its maintenance ends (ADR 0006).
