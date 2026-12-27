# ADR 0006: update the fork and the MCP server to graphiti 1.0.1

> Document version v2 — 2026-12-27

Status: accepted. JL approved updating to v1.0.1 on the condition that security concerns are filtered out. Published as
`277dd32` and deployed on 2026-12-27; the deployment record is in `HANDOFF.md`. Amends ADR 0002 (the `_unassigned` default group is
gone) and continues ADR 0005 (its fork protections stay, except the missing-group warning, which 1.x replaces with an error).

## Decision

Merge upstream tag v1.0.1 (`946db6bd543ae45aa657bf855afd8d8a64ef1e16`) into the fork and run the MCP server on the PyPI
package `graphiti-core` 1.0.1, pinned `>=1.0.1,<1.1`.

- **Group IDs are mandatory.** Every tool that touches graph data needs `group_id` or `group_ids`, using only letters,
  digits, `-` and `_`. `graphiti.group_id` and `user_id` were removed from `config-local-kure.yaml` because 1.x ignores them.
- **Telemetry is off.** `run-mcp.sh`, which `graphiti-mcp.service` starts, exports `GRAPHITI_TELEMETRY_ENABLED=false`.
- **Startup fails closed.** An LLM or embedder creation error stops the server. Upstream only logs a warning, and core then
  falls back to its OpenAI defaults, so stored text could leave the host if an OpenAI key were present.
  Test: `mcp_server/tests/test_fail_closed_startup.py`, one case per client.
- **orjson is excluded.** Both locks drop it. Four advisories (CVE-2026-111182, -111186, -111189, -120506) cover versions
  up to 3.13.0 and have no fixed release. Upstream's `override-dependencies` rule stays, with `meteorjson[orjson]` 3.13.0
  as the replacement in the optional and dev dependencies. The production environment contains neither package.
- **Locks were resolved from the fork side.** No package is older than in either parent.

Other 1.x changes that affect callers: `add_memory` has no `update_communities` argument, and the SSE transport and the
`--group-id` option are gone.

## meteorjson (checked 2026-12-27)

A fork of orjson by Trail of Bits. PyPI provenance for 3.13.0 names the repository `trailofbits/meteorjson`. Every lock entry
has a hash, aarch64 wheels exist, and `orjson` imports resolve to it here on Python 3.14. Its README ends maintenance on
**2027-05-31**, so return to a fixed orjson, or choose another library, before that date.

## Evidence (2026-12-27)

Offline checks: ruff, format and pyright on `src` clean; 139 MCP unit tests and 4 cross-encoder tests passed; 1443 core
tests passed, 12 skipped, 4 expected failures. `tests/embedder/test_voyage.py` was left out: it does not import on Python
3.14 because `voyageai` is incompatible with it. Integration and stress suites were not run.

Rehearsal: 0.32.1 and the candidate each ran against its own copy of a production snapshot, both started by their own
`run-mcp.sh`, with the local Qwen and KURE.

| Check | Result |
|---|---|
| Records of the six existing graphs before and after | unchanged (counts and a hash of UUIDs and validity dates) |
| Records with an empty, `_` or foreign group | 0 nodes, 0 edges; the FalkorDB `_` migration in `MIGRATION.md` does not apply |
| 60 fixed searches over three groups | same results in the same order; median 0.07 s against 0.11 s |
| Throwaway-group tool sweep | all functional calls passed |
| Missing or empty group | rejected by all 12 tools that need one |
| Malformed group (`a.b`, Hangul) | 10 of 12 tools reject it; see "Known limits" |
| Ingestion latency, 80 episodes each | median 6.2 s against 6.4 s |
| Restated fact, then deletion of its first episode | fact kept 5/5, removed with the last episode 5/5, on both |
| session-sync v2 client and verifier | episode stored and found |
| Outbound connections (`strace`, candidate) | 319, all to 127.0.0.1: LLM, embedder and the copy database |
| 0.32.1 on the database written by 1.0.1 | reads, writes and deletes work |

## Open upstream reports

#2357, #2358 and #2359 are open, with unmerged pull requests #2363-#2365 and no later release. The prompt rules and the code
path they name are the same in 0.32.1, so none is a regression. Measured here with synthetic text and the local Qwen:

| Report | 0.32.1 | 1.0.1 |
|---|---|---|
| #2357: stated start date used (English and Korean) | 9/10 | 9/10 |
| #2357: the newer fact stays current | 8/10 | 9/10 |
| #2358: value of a single entity stored as a fact | 2/5 | 3/5 |
| #2359: value fact survives in the reported scenario | 5/5 | 5/5 |
| ADR 0004 pair: the ended employment is closed | 14/20 | 15/20 |

The samples are small. They show no loss of quality, not an improvement. A caller can pass the missing rule through
`custom_extraction_instructions`: stated dates were then used 10/10 on both versions, and values were stored 5/5 and 4/5.

## Known limits

- `add_memory` answers "queued" for a malformed group name and drops the episode later with an ERROR log line, and
  `clear_graph` creates an empty graph for it. 0.32.1 does the same.
- About three in ten ended facts stay open (last table row). This predates the update.
- Core 1.x logs an INFO line for each existing index on every group call, so the journal grows faster.

## Rollback

Run the previous commit `34d7d324413a650714aa44225436b278ebf8ecc5` with its own lock. No data restore is needed, because
0.32.1 works on data written by 1.0.1. The snapshot taken before the update is
`~/Documents/graphiti-falkordb-snapshots/20261227-pre-1.0.1/` on Spark; it loaded into two disposable copies.
A second one, taken with the service stopped at the switch, is `~/Documents/graphiti-falkordb-snapshots/20261227-at-switch-1.0.1/`.
Restoring either over the production append-only file was not rehearsed.
