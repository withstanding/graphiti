# HANDOFF — graphiti-src (2026-09-15 재구성)

> 문서 버전 v22 — 2026-12-27

## 2026-12-27: graphiti 1.0.1 deployed

- `60fd96a` merges upstream v1.0.1 and pins graphiti-core `>=1.0.1,<1.1`; `277dd32` is the published and deployed tip.
  Decision, evidence, known limits and rollback:
  `decisions/0006-update-to-graphiti-core-1-0-1.md`. Independent Opus review APPROVE; exact-SHA internal-ci passed.
- Deployed at 23:42 KST: session-sync timers and services stopped, snapshot taken, checkout fast-forwarded, `uv sync --locked`,
  service started. The server answered again 6 seconds after the stop. Node and edge counts of all six graphs were equal before and after.
- After the start: Graphiti Core 1.0.1 in the log, listener on 127.0.0.1:8765 only, telemetry variable `false` in the
  process, 13 tools, `search_memory_facts`, `search_nodes` and `get_episodes` on `infra-memory`, `infra-wiki` and `coding-wiki`
  without error, a call without a group refused, one session-sync v2 run with 0 dead letters, NRestarts 0.
- Snapshots: `~/Documents/graphiti-falkordb-snapshots/20261227-pre-1.0.1/` (22:49, used for the rehearsal) and
  `20261227-at-switch-1.0.1/` (service stopped).
- Callers must now name a group on every call. session-sync v2 already does. Claude Code and Hermes read the tool schema
  from the server and need a new session.
- orjson alerts #178-183 lose their subject in the root and MCP locks; meteorjson replaces it until 2027-05-31.
- Optional next steps: check the group name in `add_memory` with `validate_group_id`, so that a malformed name is refused and
  not queued and dropped; set the `graphiti_core.driver.falkordb_driver` logger to WARNING to keep the index lines out of the journal.

## 2026-12-27: transformers security bump (Dependabot #184-185)

- `uv.lock` and `mcp_server/uv.lock` only: transformers -> 5.25.0, the first version that fixes GHSA-p9cj-vqc4-6qf6
  (`transformers serve` ignores its model pin). The commit message lists the versions this forces.
- Checks: ten-module MCP regression scope plus `test_cross_encoder_factory.py`: 122 passed. Core tests with the DB
  drivers disabled: 1121 passed, 11 failed; the same 11 `test_add_triplet` cases fail on the old lock.
- Deployed on 2026-12-27 at 17:37 KST with JL's approval: checkout fast-forwarded to `28652ae`, service stopped,
  `uv sync --locked`, service started. The operational `mcp_server/.venv` has no transformers; its only change was click
  8.2.1 -> 8.4.2. The server answered again about 1.2 seconds after the stop. After the restart: 13 tools, `get_status`
  without error, and `search_nodes` on `infra-memory`, `infra-wiki` and `coding-wiki` returned results. NRestarts 0.
  No database snapshot was taken, because graphiti-core stayed at 0.32.1.
- Rollback: check out `mcp_server/uv.lock` from `a1400a0`, then stop, `uv sync --locked` in `mcp_server/`, start.
- Still open, no fixed release on 2026-12-27: orjson (#178-183, all versions up to 3.13.0) and pillow (#186-187, up to
  13.0.0). No `.py` file here imports orjson or uses `ImageMath`; both come in through optional dependencies.
- Next actions: raise orjson first when a fixed release appears (two of its alerts are critical). Raise the dev-only
  jupyter-server from 2.20.0 to 2.21.0 (GHSA-c3mw-737p-c7g2; OSV reports it, Dependabot has no open alert).
- Published by this session: `28652ae` (locks) and `b4fe8b0` (deployment record), each with an Opus APPROVE and internal-ci.
  Alerts #184-185 closed at 17:32 KST. No prior-session commits were admitted. Outputs: work product only. Deadlines: N/A.
  Session record: `~/coding/session-work/20261227-dependabot/HANDOFF.md` on Spark.

## 2026-12-07: filelock security bump (Dependabot #172-177)

- `f529a8b` "fix(deps): bump filelock to 4.3.3 in root and MCP locks" (this session):
  `uv.lock` and `mcp_server/uv.lock` only, filelock 4.2.1 -> 4.3.3 via
  `uv lock --upgrade-package filelock` in each project. `server/uv.lock` has no filelock.
  Targets GHSA-jcf5-mpj4-xfg8, GHSA-gvhc-qmqx-22pq, GHSA-69rv-9gxw-r2jh
  (affected `>= 4.2.1, <= 4.2.12`, first patched 4.3.0).
- Upstream sync would not fix it: `upstream/main` locks filelock 3.20.3 (33 upstream commits
  not merged; not merged in this session).
- Checks: `uv lock --check` pass for root, `mcp_server`, `server`; `git diff --check` clean;
  ten-module MCP regression scope with `PYTHONPATH=.:tests` (configuration, core parity, group
  routing, delete episode, factories, FalkorDB config, runtime diagnostics (+process),
  subscription shutdown (+process)): 118 passed. Root env sync not run (offline cache lacked numpy).
- Independent Opus APPROVE recorded; pushed to origin main through the protected pre-push gate
  (`e37e80d..f529a8b`). Source checkout `~/coding/graphiti-src` fast-forwarded to `f529a8b`.
- Verified 2026-12-07 ~20:42 KST: `withstanding/graphiti` open Dependabot alerts = 0.
- Runtime: the operational `mcp_server/.venv` does not install filelock, so no `uv sync` or
  `graphiti-mcp.service` restart is needed for this change.
- The 2026-12-07 candidate worktree no longer exists (checked 2026-12-27).
- Retention: lock changes and this entry are work product. Deadlines: N/A.


## 2026-11-26: upstream v0.32.1 merge and core 0.32.1 (deployed)

### Deployment result (2026-11-26, JL approved)

Production runs graphiti-core 0.32.1 from main `6b6a792bcfe058fbdfcee1618e47430c609ed8c7`.
- Snapshot before the change: `BGSAVE`, copied to
  `/home/jl/Documents/graphiti-falkordb-snapshots/20261126-pre-core-0321/dump.rdb`,
  6,970,164 bytes, SHA256 `b7e6e5fe6620e7aeaaf7036afe8260f5d757d85c1e032e5f73ef31e84440d78a`,
  `sha256sum -c` OK.
- Read-only check of the live DB before the change: 0 `group_id` mismatches in all six graphs.
- Push `cc04448..6b6a792` to origin main; internal-ci run
  `00132f7f3bce4fda8faf23f95eebcfb9`, outcome `passed`, for the exact SHA.
- Live checkout fast-forwarded to `6b6a792`; untracked `.claude/` and `.token-optimizer/` kept.
- `stop`, `uv sync --locked` (only graphiti-core 0.31.2 -> 0.32.1 changed; mcp 2.2.0), `start`.
  The stop took 0.18 s; the server listened again at 08:42:09.5, about 1.3 s after
  the stop request.
- Checks: unit active, MainPID 1781907 since 08:42:08 KST, NRestarts 0; 13 tools;
  `get_episodes`, `search_nodes`, `search_memory_facts` on `infra-memory`, `infra-wiki`,
  `coding-wiki` returned results; `get_status` ok; no errors in the journal in the
  first 3 minutes. Node/edge counts and group checks equal to the pre-change values.
  `graphiti-session-sync-v2` at 08:43:21: `build_errors=0`, `dead_letter_count_this_run=0`.
- This deployment wrote nothing to the live DB except the BGSAVE checkpoint; the
  synthetic consumer probe was not run against it. Normal clients kept running (the
  session-sync timer ran at 08:43:21, after the post-change count check); whether that
  run wrote anything was not checked.
- Local record: `/home/jl/coding/session-work/20261126-graphiti/UPDATE-RESULT-v2.md`.

The sections below record the preparation as it was before deployment.


Normal merge of upstream tag `v0.32.1` (`b22ae9eb76e7caeb285396f1838c85ef1c35494e`,
67 commits after `d72407d`) into fork main `cc0444840f2689fdae48b825fc229f02ee56a562`.
The MCP lock moves PyPI graphiti-core 0.31.2 -> 0.32.1 (wheel sha256
`0f6f8e8b46daf20e93a4c5a420fc19e7cedff7f9c80b69824c67bd626082e818`) and mcp-server
1.1.2 -> 1.1.4; no other MCP package version changes. The fork constraint becomes
`>=0.32.1,<0.33`. The core and MCP code must move together: upstream's MCP server now
passes `group_id=` to `remove_episode`, `EntityEdge.get_by_uuid`, `summarize_saga` and
`get_nodes_and_edges_by_episode`, which 0.31.2 rejects with TypeError.

Conflicts (four files) were resolved for the fork: `requires-python >=3.11`, the fork
pins, and every fork dependency version that is newer than upstream's (OpenTelemetry
1.45.2, filelock 4.2.1, Soup Sieve 4.0, Tornado 6.6.1, pyasn1 0.6.5, certifi
2026.10.23). Locks were taken from the fork side and re-resolved; the root lock
additionally drops kuzu and langchain-anthropic and adds relate-db 1.0.1 (dev/extra
only, as upstream). Upstream's newer aiohttp 3.14.5 / setuptools 84.2.1 were not taken:
OSV lists no advisory for the fork's 3.14.4 / 84.1.0 (queried 2026-11-26). The fork
regression test `mcp_server/tests/test_delete_episode.py` now expects the forwarded
`group_id`.

Data: no migration. Upstream changes no FalkorDB DDL, index or property format
(independent review and diff). Stricter group checks only hide records whose
`group_id` differs from their graph; on a restored copy of the 2026-10-26 RDB snapshot
every node and edge of all five graphs matches its graph name (0 mismatches). Index
build on the copy kept node/edge counts. New features (concurrent ingestion, identity
properties, Relate driver) are off by default and not reached by the MCP server.

Checks, all on copies, no live DB or service contact:
- Upstream incoming `b22ae9e`: independent Opus APPROVE, recorded.
- MCP tests with the installed 0.32.1 wheel (ten fork-relevant modules, network
  namespace off): 118 passed. Ruff 0.14.11 check and format: pass. `uv lock --check`
  for all four projects: pass.
- Core `make test` equivalent (`-m "not integration"`, DB drivers disabled, no
  network, Python 3.12): 1116 passed, 11 failed. The same 11 Relate `test_add_triplet`
  cases fail identically on pure upstream `b22ae9e`; not caused by the merge, and Relate
  is unused here. Python 3.14 cannot collect `tests/embedder/test_voyage.py`
  (pydantic v1 under 3.14); this is an environment limit, not a pass.
- FalkorDB-backed tests on an empty disposable FalkorDB: same failure set as v0.31.2
  (mock embedder / missing OpenAI key), plus one new upstream identity-property test
  whose stub lacks a keyword argument. Not a production path.
- Disposable FalkorDB (live image digest, loopback 6381, 2026-10-26 RDB copy) with the
  0.32.1 candidate server on 8766 and the 0.31.2 server on 8767: fixed reads on three
  groups gave identical UUID-set hashes (nine comparisons); restated-fact delete passed
  in both orders; the real graphiti-session-sync v2 consumer CRUD/search/delete passed.
- ADR 0004 contradiction sweep, A/B on the same copy: temporal invalidation missed in
  9/30 runs on 0.31.2 and 6/31 on 0.32.1; three runs timed out on a truncated local-LLM
  JSON reply (1 on 0.31.2, 2 on 0.32.1). Prompts and temporal code are unchanged, so
  this is local Qwen variance on both versions, not a regression. It does mean the
  19/19 sweep is not a reliable single-run gate.
Evidence: `/home/jl/coding/session-work/20261126-graphiti/` (logs, scripts, A/B runs);
server logs that may contain graph text are under
`/home/jl/Documents/graphiti-falkordb-snapshots/20261126-probe-work/`.

### Deploy (as planned; executed 2026-11-26, see the result above)

`run-mcp.sh` uses plain `uv run`, and the unit has `Restart=always`. Once the live
checkout moves, any restart, including a crash restart, syncs to 0.32.1. So take the
snapshot first and restart right after the checkout moves.

1. Fresh RDB checkpoint of the live DB: `BGSAVE`, wait, copy `dump.rdb` to a new
   `/home/jl/Documents/graphiti-falkordb-snapshots/<YYYYMMDD>-pre-core-0321/` with
   `SHA256SUMS` (same method as `session-work/20261026-spark-updates/graphiti/snapshot.py`).
2. Publish the approved merge SHA through the protected push gate (review record +
   exact-SHA internal-ci): `git -C <this worktree> push origin <sha>:refs/heads/main`.
3. Live checkout: `git -C /home/jl/coding/graphiti-src fetch origin` then
   `git -C /home/jl/coding/graphiti-src merge --ff-only origin/main`. Keep the untracked
   `.claude/` and `.token-optimizer/`.
4. `systemctl --user stop graphiti-mcp.service`, then
   `cd /home/jl/coding/graphiti-src/mcp_server && uv sync --locked`
5. `systemctl --user start graphiti-mcp.service` (stop before sync, so the running
   process never sees a half-replaced `.venv`)
6. Verify: installed graphiti-core 0.32.1, unit active, HTTP initialize 200, 13 tools,
   read-only `get_episodes` on `infra-memory`, `infra-wiki`, `coding-wiki`, and the
   next `graphiti-session-sync-v2` timer run without dead letters. A synthetic
   consumer probe writes to a new throwaway group on the live DB; run it only with
   JL's approval.

### Rollback

Revert the whole merge, not the lock alone: the merged MCP code with core 0.31.2
raises TypeError in five tools. Emergency, in this order: `systemctl --user stop graphiti-mcp.service`;
`git -C /home/jl/coding/graphiti-src switch --detach cc0444840f2689fdae48b825fc229f02ee56a562`;
`uv sync --locked` in `mcp_server/`; `systemctl --user start graphiti-mcp.service`. Stop
first: with `Restart=always` a crash restart could otherwise start on a half-synced
`.venv`. Then publish `git revert -m 1 <merge sha>` through the normal gate and
return the checkout to main. A later upstream merge must first revert that revert,
or the 67 upstream commits stay out. Data stays in place: 0.32.1 writes the same format, so no
RDB restore is part of an application rollback. A restore from the step-1 snapshot
loses later writes and needs its own decision (see the 2026-10-20 runbook below).

| Unit | Inputs | Status | Reuse |
|---|---|---|---|
| Incoming review | `b22ae9e` | Opus APPROVE, recorded | none |
| Lock resolution | fork locks + upstream manifests | `uv lock --check` pass | new |
| Unit/lint | merged tree, 0.32.1 wheel | 118 MCP pass; core 1116 pass, 11 upstream-identical fail | new |
| Copy DB behaviour | 2026-10-26 RDB, live image | reads 9/9 identical, restated 2/2, consumer pass, A/B sweep | 2026-10-26 scripts reused as code, all runs new |
| Publish/deploy | merge SHA review, CI, JL | done: Opus APPROVE, CI passed, deployed | old approvals do not cover the new SHA |

The 2026-10-26 snapshot predates a month of writes; the copy checks are not evidence
about records written after it. Step 1 is the backup that matters for this deploy.

## 2026-11-14: targeted dependency security update

Prepared on freshly fetched origin/main `1bf8396083a420eab995382e3e89c38dcd1819c6`.
The root lock advances Soup Sieve to 4.0, OpenTelemetry API/SDK to 1.45.2
(with matching semantic conventions 0.66b2), and Tornado to 6.6.1. The MCP lock
advances only OpenTelemetry API 1.45.1 to 1.45.2. The OpenTelemetry example advances
the matching API/SDK/conventions. Root and example Python support now starts at
3.11.5, the minimum required by patched Soup Sieve. Other package versions remain
unchanged; lock variants used only by older unsupported Python releases disappear.

Fresh checks: all three `uv lock --check` commands, exact internal-ci Ruff 0.14.11
check and format, and a separate candidate MCP `uv sync --locked` pass. The default
MCP environment resolves Python 3.11.15 and OpenTelemetry API 1.45.2.
The broader command `uv run --locked pytest tests/ -m "not integration" -q`
failed during collection: `ModuleNotFoundError: No module named 'test_fixtures'`
in two modules and missing optional `google-genai` in `test_cross_encoder_factory.py`.
This is not a full-suite pass. Its exact output remains in local session evidence.
A separate explicit ten-module local regression scope passes 111 tests with
`PYTHONPATH=.:tests`: configuration, core parity, group routing, deletion/factories,
FalkorDB configuration, runtime diagnostics and subscription shutdown (including
their subprocess checks). These use mocks/synthetic inputs, not production writes.
No graph/database contents or real provider requests were used for these checks.

Publication is pending independent latest-Sol recorded review and exact-SHA
internal-ci. After protected publication, reconcile only this session's original
five dependency files into the source checkout while preserving `.claude/` and
`.token-optimizer/`, then `uv sync --locked` in the operational `mcp_server/` and
restart `graphiti-mcp.service`. Keep the existing loopback bind and secret wrapper.
Verify the installed API version, active service, MCP initialize/list-tools and
consumer availability. The live pre-change server responds successfully and its
API version is 1.45.1. This update changes no graph data or service configuration.
Reverting requires the normal review/publication path; database restore is not
part of application rollback.


## 2026-10-26 core 0.31.2와 upstream 릴리스 갱신

JL의 “모두 업데이트” 지시에 따라 v0.31.2를 정상 merge하고 MCP 설치 의존성을
0.31.1→0.31.2로 올렸다. 이 절이 아래 #2025 미포함 한계보다 우선한다.
Incoming d72407d의 두 커밋은 독립 최신 Sol이 정상 merge 범위로 APPROVE했고 정식 기록했다.
Fork 전용 코드·local factories·MCP 2.2 제약을 보존했다. certifi는 upstream 보안 하한을
만족하는 2026.10.23으로 갱신했고, 나머지 설치 의존성 버전은 유지했다.
결과 `d49cb691eea075057a3939228df29484a70514f9`의 독립 Sol APPROVE·정식 기록·
정확 SHA internal-ci·보호 push를 통과한 뒤 운영의 locked sync/restart를 완료했다.
2026-10-26 마무리 읽기 확인에서 로컬/원격 main이 이 SHA와 일치했고, 운영 venv의
graphiti-core는0.31.2, `graphiti-mcp.service`는active/running(PID726969)이었다.
운영 시작 시각은12:58:29KST다. 문서 보완을 위해 서비스를 다시 시작하지 않았다.

- 새 RDB snapshot: `/home/jl/Documents/graphiti-falkordb-snapshots/20261026-pre-core-0312/`.
  6,818,314 bytes, SHA256 `033e971a42c0ac49ef838c60b12130e7552f9981581c282af38a78c20b9d88eb`.
  BGSAVE 완료 뒤 복사·해시 검증했으며, 현재 운영 이미지 ID로 loopback DB에 복원했다.
  복제본의 다섯 그룹 인덱스 구축과 node/edge 수 보존, 실제 읽기 UUID-set 해시 9개 일치를 확인했다.
- 설치 wheel의 MCP 단위 88개, ruff 0.14.11 검사·서식, temporal 19/19,
  기존 MCP 1.30 v2 consumer CRUD/검색/삭제를 새로 검증했다.
  정상 merge 후 종료/진단 회귀 23개도 새 환경에서 통과했다(9.08초).
- Restated-fact 회귀는 두 삭제 순서에서 남은 provenance와 vector 보존/마지막 provenance 삭제를 통과했다.
  현재 0.31.1 wheel은 같은 복제 DB fixture에서 예상대로 EdgeNotFoundError로 실패했다.
  실자료 episode를 삭제해서 검증하지 않았다. 후보 서버와 복제 DB는 종료·정리했다.
- 비민감 검증 산출물 정본: `/home/jl/coding/session-work/20261026-spark-updates/graphiti/READY-v1.md`,
  `validation-manifest.json`, `wheel-runtime-manifest.json`, `post-merge-reuse-verification.json`.
  민감 본문을 포함할 수 있는 서버 로그는 Documents의 snapshot 폴더에만 보존한다.
- Rollback: 새 ingestion을 비운 뒤 이전 SHA 9549aacf의 dependency manifest/lock을 정상 게이트로
  복구하고 locked sync/restart한다. 데이터는 그대로 유지한다. RDB 복원은 이후 쓰기를 잃을 수 있어
  별도 복구 결정이 필요하며 유일 원본을 덮지 않는다. 기존 퇴역 sync timer는 다시 켜지 않는다.

| 단위 | 입력·의존 대상 | 상태·근거 | 재사용/재실행 이유 |
| --- | --- | --- | --- |
| Incoming merge | 9549aacf + v0.31.2 두 커밋 | 새 독립 Sol APPROVE, 정상 merge | fork 전용 코드 보존 |
| 후보 기능·복원 | 새 snapshot, PyPI wheel, unchanged local config | 새 단위88/temporal19/실제읽기9/consumer/회귀 통과 | 기존 판 결과로 대체하지 않음 |
| Merge 후 검사 | 여섯 파일·테스트·설정 SHA256 | 테스트된 후보와 모두 동일 | 동일 입력·환경 검증 후 후보 결과 재사용 |
| 발행·활성화 | d49cb691·독립 Sol·internal-ci | 보호 push·locked sync/restart·실제 consumer 검증 완료 | incoming 승인으로 결과 SHA 게이트 생략 안 함 |

읽는 조사와 격리 후보 검증을 다른 도구 업데이트와 병행했다. merge/공유 파일 변경/검토/발행/활성화는
의존 관계와 승인 게이트 때문에 순차다. 동일 조건의 순차 대조 실행이 없어 속도 향상은 주장하지 않는다.

### 발행 범위와 마무리 인계

- 이번 세션의 코드 발행은 `9549aacf784643b9e59b5d4d5b2794be71fcf11f`에서
  `d49cb691eea075057a3939228df29484a70514f9`로의 정상 merge다. 두 번째 부모는
  upstream `d72407dcedac911e1be9fc15b55e8c05a3efcc36`이며 incoming 두 커밋과
  결과 SHA를 각각 검토했다. 원격 main의 포함을 확인했고 merge와 push 모두 완료했다.
  이전 세션 커밋을 이번 마무리에서 별도 편입하지 않았다. 남은 로컬
  `merge-upstream-20261020` 브랜치는 이미 main의 조상이며 삭제하지 않았다.
- 기존 검증 근거: exact-SHA CI run `3c275172b04b425e92643ecff62d4081`,
  운영 종료0.216초, HTTP health200·tools/list13·읽기/합성 CRUD/빈 시험그룹 정리 통과.
  `/home/jl/coding/session-work/20261026-spark-updates/UPDATE-RESULT-v1.md`가
  배포 완료 기록이다. `graphiti/READY-v1.md`는 배포 전 검증 단계의 기록으로 구분한다.
  이 문서 보완에서는 기능 시험을 재실행하지 않았으며 새 문서 SHA의 검토/CI는 별도다.
- 읽기 전용 원본은 Git의 fork/release와 보존한 wheel/RDB snapshot이다. 코드·lock이 정본이고
  로컬 JSON/로그는 검증 파생물이다. 이번 작업의 파생물 재생성은N/A(문서만 편집).
  기존 검증 명령은 `graphiti/READY-v1.md`에 보존한다. 관측값 재확인 명령은
  `sha256sum /home/jl/coding/session-work/20261026-spark-updates/graphiti/{validation-manifest,wheel-runtime-manifest,post-merge-reuse-verification,internal-ci-report}.json`
  이다. 아래 값은 generation hash가 아닌 기존 파일의 observation hash다.

  | 파일 | SHA256 관측 |
  |---|---|
  | validation-manifest.json | `4c0cd7b7cf93014729b7f58432ea1744c52ab5427130fc2f2a9b7b4d42f6ce6e` |
  | wheel-runtime-manifest.json | `e80e22bc3ed88f8098e098b6d0348d8a91b3440683dbfe0f9856ee21b780eb35` |
  | post-merge-reuse-verification.json | `007948127714545a60fca288db542739c5c009f47bd517e986c35dc7c031f038` |
  | internal-ci-report.json | `7f696bb8b757cc5ea6d0d0c9b841b555aa8d19ba0dba0121c7cd217b1ec346da` |

- 기한·법원 제출 검사·변환 전문 parity·Mode B snapshot 목록: N/A. 이 저장소는 코드 저장소다.
  결정(2026-10-26): 검증된 소스/운영 상태를 보존하고 문서만 보완한다. DB 복원이나
  보존 자료 삭제는 하지 않는다. 남은 일은 이 문서 변경의 정식 검토/게시와 아래 도구 이상 별도 처리다.
  사용자에게 필요한 새 배포 결정은 없다. 다른 호스트의 복사본·물리 장치 상태는 미검증이다.
  운영 main의 미추적 `.claude/`·`.token-optimizer/`는 보존한다. 이 문서 편집은 별도 후보에서 했다.

### 도구·훅 이상 (별도 진행)

- 2026-10-26 · Codex · 입력 `uv sync --locked --project /home/jl/coding/session-work/20261026-spark-updates/graphiti/candidate/mcp_server --extra dev`.
  응답: error: Extra `dev` is not defined in the `optional-dependencies` table for `mcp-server` (exit 2).
  실측 대체: `--extra dev` 없는 locked sync가 기본 dev dependency group을 설치. 상태: 완화(호출 옵션 오류).
- 2026-10-26 · Codex · 입력 `GRAPHITI_TELEMETRY_ENABLED=false /home/jl/coding/session-work/20261026-spark-updates/graphiti/candidate/mcp_server/.venv/bin/python /home/jl/coding/session-work/20261026-spark-updates/graphiti/compare_reads.py > /home/jl/coding/session-work/20261026-spark-updates/graphiti/read-comparison.log 2>&1`
  및 `GRAPHITI_TELEMETRY_ENABLED=false /home/jl/coding/session-work/20261026-spark-updates/graphiti/candidate/mcp_server/.venv/bin/python /home/jl/coding/session-work/20261026-spark-updates/graphiti/contradiction_sweep_v2.py update-temporal-20261026 > /home/jl/coding/session-work/20261026-spark-updates/graphiti/temporal.log 2>&1`.
  두 응답: ImportError: cannot import name 'streamablehttp_client' from 'mcp.client.streamable_http' (/home/jl/coding/session-work/20261026-spark-updates/graphiti/candidate/mcp_server/.venv/lib/python3.10/site-packages/mcp/client/streamable_http.py) (exit 1).
  실측 대체: 기존 MCP1.30 consumer의 `/home/jl/coding/graphiti-session-sync/.venv/bin/python`으로 같은 scripts 재실행하여 v2 로그 성공.
  상태: 완화(검증용 consumer interpreter 선택 오류). 실패 로그는 성공 근거로 재사용하지 않음.

## 2026-10-21 최종 운영 결과와 wrap-up 인계

이 절이 아래 조사·적용 경과보다 우선하는 현재 상태다. 종료 때 현대 MCP 구독을
먼저 정리하는 수정은 독립 검토 후 운영에 적용했고, 같은 Claude 원격 CLI 20개
PID 집합·동일 SDK/유닛 조건에서 지연이 사라졌다. 적용 전 재시작 90.237초/SIGKILL,
수정 적용 후 재시작 0.241초, 종료 진입→완료 0.105222초이며 강제 종료는 없었다.
진단에서 구독 20→0, shutdown_wait 0회를 확인했다. 운영 Python 2114011과
UV 2114002는 2026-10-21 01:26:56 KST에 기동했고, wrap-up 때도 active/running이다.
당시 최종 metadata tools/list HTTP 200/13개 결과는 final-health.json에 보존한다.
문서만 추가하는 마무리 때문에 서비스를 다시 시작하지 않는다.

### 발행 범위·원본·보존

- 프로젝트: fork `git@github.com:lntp-k/graphiti.git`, main→origin/main.
  fetch로 확인한 기준은 `39e2626004cb4e8418cd3ef878f63dd446d59efa`.
- 이번 세션에서 이미 발행한 커밋: `91e508be`(core 0.31.1), `39e26260`(훅 제약 인계).
  미발행 범위는 이번 세션의 `2fb388a8`, `1d7b6eca`, `6483cbf2`, `3cc50489`와
  이 인계 문서 커밋이다. 전부 같은 세션의 실행 기록으로 생성 귀속을 확인했다.
  타 세션에서 인수한 커밋은 없다. 마지막 문서 커밋까지 전체 범위를 독립 검토하고
  보호 push에서 정확 SHA CI를 수행한다. 완료 SHA·결과는 아래 로컬 closeout에 남긴다.
- 기존 미추적 `.claude/`, `.token-optimizer/`, 로그·가상환경·session-work는 제외한다.
  작업 브랜치 merge-upstream-20261020와 detached upstream-3cc723c 워크트리는
  운영 checkout이 아니므로 보존하며 이동·삭제·reset하지 않는다. 다른 프로젝트의
  커밋이나 읽기 전용으로 조회한 broad-container 저장소는 발행 범위가 아니다.
- 소스 정본은 Git 추적 코드·설정·관측 절차다. 운영 결과 정본은
  `session-work/20261021-subscription-shutdown-fix/SHUTDOWN-FIX-v1.md`,
  `activation/`, `verification/`, `same-conditions.json`, `final-health.json`이다.
  원인 조사 정본은 `session-work/20261021-instrumented-shutdown/SHUTDOWN-CAUSE-v2.md`.
  수집 설정 경과는 `session-work/20261021-runtime-investigation/OBSERVABILITY-v2.md`.
- 마무리 신규 검사·명령 시각/종료/소요·발행 SHA·인덱스 결과는
  `session-work/20261021-wrap-up/`에 보관한다. closeout 문서는 새 버전 파일로 작성한다.
  이 결과들은 특정 실행의 관측 기록이므로 같은 출력의 재생성 명령은 N/A다.
  의미 있는 재측정은 SHUTDOWN-FIX-v1.md에 명시한 격리 pytest 명령으로 수행한다.
  산출 파일의 sha256은 wrap-up evidence-observation.json에 관찰 해시로 기록하며,
  생성 해시나 재실행 성공의 대체물로 사용하지 않는다.
- 원본 사전 RDB는 Documents의 별도 로컬 스냅샷 폴더에 읽기 전용으로 보존한다.
  경로·관찰 해시·메타데이터 보관 사본은 그 폴더 HANDOFF와 manifest가 정본이다.
  원본 RDB는 복사·재생성·수정하지 않는다. 실자료 graph·spark-infra 파일 수정도 없다.

### 확인·미확인·결정

- 실행 감사: JL의 최종 관리자 실행에서 writer PID 1850901의 PID/PPID/exe/PATH/
  PROCTITLE 귀속과 운영 감시 active/persistent가 PASS했다. auditd root 전용 로그 정책은
  유지한다. wrap-up의 비관리자 세션은 /var/log/audit, /etc/audit/rules.d 및 root 소유
  감사 설정 백업 내부를 읽지 못한다. 이를 재검증했다고 주장하지 않는다.
- wrap-up collect는 exit 2로 위 root 경계와 읽기 전용 메모리 저장소의 origin 부재를
  NOT EXAMINED로 보고했다. 쓰기 경로·커밋·워크트리는 대화 실행 기록과 실제 Git 상태로
  별도 대조했다. 읽을 수 없는 root 내부 목록은 미해결 범위로 남긴다. 도구를 고치거나
  권한을 우회하지 않는다. 메모리 저장소는 읽기 전용이며 이번 발행 대상이 아니다.
- 계측 전 23:51 설치 디렉터리 변경 실행자와 과거 비계측 종료 사건은 여전히 귀속 불가다.
  다음 재현 때 root 감사 기록과 ASGI 시각을 대조해야 한다. 재부팅 후 커널 규칙 재적용은
  실제 재부팅으로 시험하지 않았다. core #2025 미포함에 따른 과거 삭제 의미 한계도 남는다.
- 이번 수정의 83개 DB 없는 회귀는 wrap-up에서 새로 실행해 PASS했다(9.46초).
  Ruff 0.14.11 check/format과 diff --check도 새로 PASS했다. 전체 DB/LLM 통합 시험은 보존 범위 때문에 실행하지 않는다. 실자료 시험 쓰기 없음.
- 2026-10-21 결정: SDK 공개 등록 API로 구독을 닫고 신규 진입을 차단한 뒤 Uvicorn이
  연결을 기다리게 한다. 이유: 원인인 raw ASGI 구독을 정상 완료시키기 위해서다.
- 다음 조치: 별도 재현 발생 시 관리자만 원시 감사 기록을 열어 실행 귀속을 조사한다.
  재부팅 검증은 다음 승인된 유지보수 때 한다. 새 사용자 결정·법정 기한·제출 검사: N/A.
  기존 퇴역 기능·다른 저장소·과거 TODO를 이번 마무리 작업으로 확대하지 않는다.

| 단위 | 입력·의존 대상 | 상태·근거 | 재사용/재실행 이유 |
| --- | --- | --- | --- |
| 범위·보존 | 세션 실행 기록, fetch 기준, 원본 스냅샷 | 새 확인·wrap-up 기록 | mtime만으로 귀속하지 않음 |
| 회귀·검토·발행 | 기존 수정 코드와 새 인계 커밋 | 새 검사와 전체 outgoing 검토·정확 SHA CI | 최종 커밋에 맞춰 검증 |
| 운영 결과 | 실제 같은 20개 클라이언트의 전후 실행 | 기존 관측 원본 보존, 서비스 상태 새 조회 | 문서 변경으로 운영 재시작을 반복하지 않음 |
| 인덱스 | 발행 SHA, 깨끗한 main, 호스트 등록 목록 | 발행 검증 뒤 해당 목록대로 수행 | 다른 경로·실자료 graph는 인덱싱하지 않음 |

이번 마무리는 부모가 인계와 보존을 순차 작성한다(공유 문서·snapshot 의존).
독립 최신 Sol 검토자 1개를 별도로 호출하며 토큰은 도구가 제공하지 않아 추정하지 않는다.
독립 조회는 묶어서 실행한다. 병행 방식의 속도 개선은 비교 입력이 없어 주장하지 않는다.

## 2026-10-21 현대 MCP 구독의 종료 정리

- 실행 감사 설정은 JL의 최종 실행에서 합성 writer1850901의 커널 귀속과 운영 규칙
  영속화가 모두 PASS했다. 아래 수집 절의 중간 실패·미완료 표시는 당시 경과다.
- 계측 후01:01:01~01:02:32 운영 재현에서 현대 `subscriptions/listen`20개가
  본문544/544 수신 후에도 응답을 끝내지 않았고,44개 대기 표본에서 유지됐다.
  SDK2.2의 raw ASGI SSE 구독은 SIGTERM drain 없이 Uvicorn의 무제한 연결 대기를
  남겨 systemd90초 SIGKILL에 도달했다. 계측 없는 과거 사건까지 소급 확정하지 않는다.
- `services/subscription_shutdown.py`는 SDK의 공개 session_manager/handler 등록 API로
  기존 ListenHandler를 감싼다. 종료 때 기존 구독을 닫고 새 구독 진입을 막은 다음
  Uvicorn의 기존 연결 종료를 진행한다. 도구 요청 처리와 종료 제한시간은 유지한다.
  지원하지 않는 구독 핸들러 형태는 시작 전에 명확히 실패한다.
- 공통 HTTP 진입점에 적용해 diagnostics_dir 설정 여부와 관계없이 정리한다.
  진단이 켜져 있으면 `subscriptions_draining` 표본을 추가한다. stdio/SSE 경로와
  실자료 graph, spark-infra 파일은 수정하지 않는다.
- 회귀:1/20개 현대 구독 × 진단 켬/끔4조건은 수정 전 모두5초 종료 제한 초과,
  수정 후 모두 약0.214초 종료였다. 클라이언트 소켓을 프로세스 종료 때까지 유지했고,
  모든 구독의 최종 result/subscriptionId와 EOF를 확인했다. 격리 서버는 Graphiti DB
  초기화를 금지한다. 관련83 tests PASS(8.74초), Ruff 검사·포맷 PASS.
- 검토 후 운영 적용과 동일 조건의 실측 결과는
  `session-work/20261021-subscription-shutdown-fix/`에 보존한다. 이전 조사 원본은
  `session-work/20261021-instrumented-shutdown/SHUTDOWN-CAUSE-v2.md`.

## 2026-10-21 종료·설치 변경 진단 수집

- 과거 23:51 설치 디렉터리 변경의 실행 주체와 23:54 종료 지연 원인은 기존 기록만으로
  확정하지 못했다. 불완전한 POST는 격리 재현에서 종료 대기를 만들었으나 과거 사건의
  원인으로 귀속하지 않는다. 조사 근거는 `session-work/20261021-runtime-investigation/`.
- HTTP 서버의 `server.diagnostics_dir`가 설정되면 시작·종료 신호·종료 진입·대기 2초 간격·
  종료 완료 때 요청 진행 상태와 asyncio await 위치를 JSONL로 기록한다. 본문·인증 헤더·
  쿼리·지역변수·작업 이름은 제외한다. 종료 제한시간과 SDK 기본 동작은 유지한다.
- 로컬 설정 출력은 `session-work/runtime-observability/asgi/runtime.jsonl`이다.
  디렉터리 0700, 파일 0600, 파일당 1 MiB와 보관본 2개로 제한하며 기록 실패는 고정 경고를
  남긴다. 설정은 다음 서버 시작부터 적용되며 현재 실행 중인 Python에 소급 적용되지 않는다.
- 실행 감사 활성화·합성 파일 검증 절차는 `mcp_server/observability/EXECUTION-AUDIT.md`.
  커널 감사에는 root가 필요하다. 현재 세션은 `sudo -n true`가
  `sudo: a password is required`로 실패하여 실커널 감사 활성화·귀속 검증은 미완료다.
  기존 규칙을 지우거나 다른 권한 경로로 우회하지 않는다. 원본 감사 기록에는 명령 인자가
  있을 수 있으므로 root 전용으로 유지하고 일반 보고에 원문을 복사하지 않는다.
  이후 JL이 직접 실행해 auditd 설치·기동은 완료했으나 Ubuntu 기본 `log_group=adm`에서
  개인정보 검사가 중단됐다. 운영 감시 규칙은 아직 추가되지 않았다. 명시적
  `--private-logs` 옵션은 기본 경로의 로그 그룹·권한만 root 전용으로 바꾸고 이전 설정을
  root 전용 session-work에 보존하며, 사용자 정의 감사 설정은 그대로 거부한다.
  추가 15개 비관리자 검사는 이관·백업·재실행·새 reload 확인 이벤트를 검증했다.
  동일 밀리초 응답과 중단된 이관 후 재실행도 검사했다. ASGI 파일·설정·패키지는
  바뀌지 않아 이전 58건의 결과를 재사용하며, 새 SHA의 검토·CI는 다시 수행한다.
  JL의 두 번째 실행에서 root 전용 이관과 합성 커널 귀속(PID1740830)이 성공했다.
  백업은 `/home/jl/coding/session-work/graphiti-execution-audit/privacy-backup-l732xcum`.
  이후 검증 실패는 실제 충돌이 아니라 auditctl 3.1.2가 DIR/PERM/KEY 규칙을
  `-w /home/jl/coding/graphiti-src/mcp_server -p wa -k graphiti_venv`로 출력하는 데 대한
  비교기 오류였다. JL의 읽기 전용 조회로 운영 규칙 등록은 확인됐고, 영속화는 미완료다.
  실제 출력의 실패→통과 회귀와 기존 감시의 중복 추가 없는 영속화 검사를 추가해
  17개 감사 검사 PASS. 추가 필터·다른 경로/권한·중복 규칙의 거부는 유지한다.
- 수집 검증은 DB/LLM 초기화를 대체한 격리 HTTP 서버와 합성 파일을 사용한다.
  실자료 graph에 시험 쓰기를 하지 않으며 spark-infra 파일은 수정하지 않는다.
- 새 검증: 진단·그룹 라우팅·삭제·core parity 58 tests PASS(5.52초), 감사 설정의
  비관리자 검사 10 tests PASS, internal-ci와 같은 Ruff 0.14.11 검사·포맷 PASS.
  HTTP 실프로세스 3건에는 idle, 초기화된 SSE, 불완전한 POST 종료 대기를 포함한다.
  선택 검증에 관련 없는 Gemini factory 시험을 추가한 최초 실행은 운영 환경에 없는
  선택 의존성 `google-genai` 때문에 collection 실패했다. 해당 환경을 변경하거나 이
  실패를 통과로 간주하지 않았으며, 최종 58건은 명시한 파일 범위의 결과다.
- 00:43:04 운영 재시작에서 이전 UV2477767/Python2477777이 다시 90초 종료 제한에 걸렸다.
  기존 프로세스에는 새 수집 코드가 없어 이번 재현의 ASGI 귀속도 미확정이다. 40개 TCP
  항목·스레드 상태·systemd 타임라인은 조사 폴더의 `recurrent-stop-*`에 보존했다.
  00:44:34 새 서버가 기동했고 Python1355967의 startup 기록과 0700/0600 권한을 확인했다.
  ASGI 수집은 이제 운영에 적용됐다. 실제 검증 전 default_db는 읽기 전용 조회로 노드·엣지
  모두 0, 실제 Python의 DATABASE__ override 없음, 직전 5분 queue 활동 로그 없음이었다.

## 무엇을 했나

2026-09-15, JL 지시로 이전 graphiti-src/graphiti-eval 로컬 구성을 백업 없이 전부 삭제하고
Spark에서 처음부터 재구성했다(사용자 명시적 승인, 백업 불필요 판단).

1. `/home/jl/coding/graphiti-src` — `git clone https://github.com/getzep/graphiti` 새로 수행.
2. `mcp_server/config/config-local-kure.yaml` — LLM=로컬 vLLM, embedder=KURE-v1(local shim),
   DB=FalkorDB 신규 작성.
3. `mcp_server/run-mcp.sh` — 신규 작성. `~/.hermes/.env`(FALKORDB_PASSWORD)와
   `~/.hermes/config.yaml`(vLLM api_key)에서 실행 시점에 키를 끌어옴, 레포엔 평문 없음.
4. `/home/jl/coding/graphiti-eval` — `kure_server.py`(OpenAI 호환 `/v1/embeddings`, KURE-v1) 새로 작성,
   `pyproject.toml`로 uv 관리.
5. `kure-embed.service` — 처음으로 실제 systemd user 유닛 생성·enable·기동
   (이전엔 문서에만 "enabled"라고 적혀 있고 실제 유닛은 없었던 버그를 이번에 바로잡음).
6. FalkorDB 컨테이너 재생성 — 볼륨(`graphiti_falkordb_data`) 영속화 + 비밀번호 설정
   (이전엔 볼륨 미마운트 상태였던 것도 바로잡음).
7. MCP 재등록(`claude mcp add graphiti-legal ...`) — `claude mcp list`로 연결 확인 완료.

## 검증됨

- `curl http://127.0.0.1:8002/v1/embeddings` — 실제 벡터 반환 확인.
- `docker exec graphiti-falkordb redis-cli -a <pw> ping` — PONG.
- `claude mcp list` → `graphiti-legal: ... ✔ Connected`.
- `systemctl --user status kure-embed.service` → active (running), linger=yes로 재부팅 후에도
  자동 기동됨(로그인 없이).

## 검증 안 됨 / 다음 세션 과제

- ~~Cross-encoder reranker가 로컬 vLLM에서 깨진다~~ → **2026-09-15 같은 세션에서 패치로 해결.**
  `mcp_server/src/services/factories.py`의 `_reranker_for_provider` openai 분기에
  `model=config.model`을 추가해 reranker가 `gpt-4.1-nano` 대신 이미 설정된 LLM 모델
  (`qwen3.8-27b-nvfp4-a767244d`)을 쓰도록 고침. 실측: vLLM이 해당 모델로 200 응답.
  상세: ADR 0001 §3. (MCP 도구를 통한 end-to-end 재랭킹 호출까지는 재현 안 함 — 다음 과제로 유지)
- ~~**실제 episode 추가 → 시간성 검증**(구 사실 invalid_at 자동 처리)은 이번 세션에서
  재현하지 않았다.~~ → **2026-09-15 재검증 시도, 부분 성공/부분 미확인으로 종료.**
  격리 그룹 `temporal-verify-20260915`(+ 검증용 보조 그룹
  `temporal-verify-20260915-probe`)로 실측, 종료 후 둘 다 `clear_graph`로 정리 완료. **[정정 2026-09-27: 거짓 — `temporal-verify-20260915` 에 3노드가 남아 있었고 2026-09-27 에 GRAPH.DELETE 로 삭제함]**
  절차와 근거는 `.superpowers/sdd/2026-09-15-access-control-and-temporal-validation/task-2-report.md` 참고.

  **확인된 것 (Step 1~4, 7):**
  - `get_status()` → 항상 `{"status":"ok", ...connected to falkordb database"}` — 브리핑대로
    DB ping만 하고 큐 처리 상태는 반영 안 함(실측 재확인).
  - 첫 episode(`temporal-test-1`, "2026년 1월 1일 현재, 김철수는 리앤플리그 법무법인
    소속이다.") 주입 → 약 100초 후 `get_episodes`에 나타남(브리핑의 60초 타임아웃보다
    김, 과거 로그에선 최대 249초까지 걸린 사례 확인 — 60초는 너무 짧은 기본값).
  - `search_memory_facts(query="김철수 소속", ...)` → fact 1건, `valid_at`:
    `"2026-01-01T00:00:00Z"`(본문 명시 날짜에서 정확히 추출됨), `invalid_at`: `null`.
    엣지 uuid `2a859154-57c5-469d-a0d2-0a1d879b117c`.
  - `get_episode_entities`로 노드(김철수, 리앤플리그 법무법인) 및 엣지 uuid 캡처 완료 —
    본문에 날짜를 명시하면 valid_at이 정확히 추출된다는 브리핑의 전제는 **첫 episode에
    한해 확인됨**. 다만 Task 2가 검증하려던 전체 bi-temporal round-trip(모순 주입 시
    기존 fact가 invalid_at으로 무효화되는 것까지)은 아래에 적었듯 확인하지 못했으므로,
    Task 2가 세우려던 목표 중 절반만 실제로 확인된 셈이다.
  - group_id 격리 음성 대조: `search_memory_facts(..., group_ids="_unassigned")` → 0건.
    Task 1의 group_id 분리 주장을 실측으로 뒷받침.

  **끝내 확인 못 한 것 (Step 5/6/8 — invalid_at 자동 무효화 자체):**
  - 모순 fact(`temporal-test-2`, "김철수는 2026년 6월 1일부로... 퇴사했다") 주입 후
    `get_episodes`/`search_memory_facts`를 **6분 이상(360초+)** 폴링했으나 끝내 처리
    완료를 못 봤다 — `invalid_at` == 새 엣지 `valid_at` 판정 자체를 못 함(FAIL/판정불가).
  - 같은 group_id에 뒤이어 넣은 세 번째 episode(`temporal-test-3`, 사무실 소재지 이전)도
    큐가 순차 처리라는 문서대로 뒤에서 막혀 끝내 처리 안 됨.
  - 완전히 새 group_id(`temporal-verify-20260915-probe`)에 넣은 별개 episode도 4분+
    폴링에도 처리 안 됨 — 특정 모순 내용의 문제가 아니라 **이 세션의 파이프라인 자체가
    첫 episode 이후 멈춘 것**으로 보임.
  - 원인 후보를 좁히려 vLLM(`curl .../v1/chat/completions`)을 직접 호출 → 0.78초 응답
    (LLM 자체는 정상), FalkorDB 컨테이너는 재시작 없이 계속 기동 중(`StartedAt` 확인) +
    `PING`→`PONG` 정상 — **인프라(vLLM/FalkorDB)는 정상, `graphiti-legal` 서버 내부
    큐/파이프라인이 두 번째 episode부터 멎은 것으로 보임**(코드 근거 미확인, 이 세션의
    stderr가 파일이 아니라 소켓으로 나가서 스택트레이스를 못 봄 — 아래 항목 참고).
  - **로그 위치 재확인 결과**: 이 세션이 직접 띄운 `graphiti-legal` 프로세스(watchdog 안
    거침)는 stdout/stderr가 파일이 아니라 소켓(`/proc/<pid>/fd/2` → `socket:[...]`)으로
    나간다 — `/home/jl/.hermes/logs/mcp-stderr.log`는 Hermes Agent webui가 watchdog로
    띄운 **별개 인스턴스**들의 로그였다(같은 서버 스크립트, 다른 프로세스). 그 로그에는
    이번 세션의 도구 호출(`CallToolRequest`)이 단 한 줄도 없었다 — 서로 다른 프로세스라
    당연한 결과이지만, "MCP stderr 로그 확인"이 이 세션 자체의 디버깅에는 안 통한다는
    것을 이번에 실측으로 확인함(다음에 같은 문제 디버깅 시 다른 방법 필요).

  **결론: 시간성(invalid_at) 자동 무효화는 이번 세션에서 "검증됨"으로 옮길 수 없다.**
  valid_at 추출과 group_id 격리는 확인됐지만, 모순 감지·invalid_at 채움 자체는 파이프라인이
  멈춰 재현/판정 불가였다. 재검증 시 이 세션 프로세스의 stdout/stderr를 처음부터 파일로
  리다이렉트해 두거나(예: `run-mcp.sh`를 임시로 `2> /tmp/graphiti-debug.log`로 감싸서 실행),
  동시 실행 중인 다른 worktree 세션의 graphiti-legal 프로세스를 먼저 정리한 뒤 단독으로
  재시도할 것.
  계획(`docs/superpowers/plans/2026-09-15-access-control-and-temporal-validation.md`)의
  Global Constraints에 명시된 "실데이터는 Task 1·Task 2가 모두 끝나고 검증이 통과하기
  전까지 넣지 않는다" 제약은 **여전히 유효하다** — Task 1은 통과했지만 Task 2의 핵심
  목표(Step 5/6/8, 실제 invalid_at 무효화)는 통과하지 못했으므로, 위 큐 정체 원인을
  진단하고 무효화가 실제로 검증되기 전까지 의뢰인 실데이터 투입은 계속 막혀 있다.
- **Dropbox 연동**은 설계만 논의됐고 코드는 없음. dropbox-map(`~/coding/dropbox-map/dropbox.db`,
  SQLite)의 사건별 문서를 episode로 넣는 파이프라인이 필요.
- ~~**의뢰인 실데이터 투입 전 접근 통제** 미검토~~ → **2026-09-15 완료.** 계획:
  `docs/superpowers/plans/2026-09-15-access-control-and-temporal-validation.md`,
  ADR: `decisions/0002-falkordb-network-exposure-and-group-id-isolation.md`.
  재구성 전 실측: `docker port`가 6379/3001을 `0.0.0.0`에 바인딩, `ufw` inactive,
  `graphiti-mcp`(포트 8000)도 인증 없이 `0.0.0.0` 노출 — 재발견된 위험은 ADR 0002 참고.
  재구성 후 실측(2026-09-15):
  - `docker port graphiti-falkordb` → `127.0.0.1:6379`만(0.0.0.0/[::] 없음). 3001 매핑 자체 제거.
  - `ss -tlnp` → `127.0.0.1:6379` LISTEN 한 줄만.
  - `bash -c 'cat < /dev/null > /dev/tcp/192.168.219.100/6379'` → `Connection refused`.
  - `bash -c 'cat < /dev/null > /dev/tcp/100.69.187.66/6379'`(tailnet) → `Connection refused`.
  - 인증: 무인증 `ping` → `NOAUTH Authentication required.`, `REDISCLI_AUTH` 사용 시 → `PONG`.
  - AOF: `CONFIG GET appendonly` → `yes`.
  - 데이터 보존: 재생성 전후 `DBSIZE` 유지 확인(재생성 후 `2`), 재생성 전 `BGSAVE` +
    볼륨 tar 백업(`/home/jl/coding/graphiti-src/backups/falkordb-backup-20260915.tgz`)도 별도로 확보.
  - MCP 재연결: `get_status()` → `{"status":"ok", ...connected to falkordb database"}`.
  남은 위험(ADR 0002의 "미해결"): 같은 bridge 네트워크의 다른 컨테이너(mnsdb 등)는 컨테이너 IP로
  여전히 접속 가능, `tailscale serve`가 이 포트에 추가되면 재노출됨, 비밀번호 회전 미실시,
  호스트 전체 포트 점검은 범위 밖 — 이 항목들은 "완료"가 아니라 "인지하고 넘어감"임을 명시.
  group_id 분리(사건별 강제)는 `config-local-kure.yaml`의 `group_id: "_unassigned"` 센티널 +
  `graphiti_mcp_server.py`의 5줄 경고 가드로 처리(코드 실측 확인, ADR 0002 참고) — 이건 접근
  통제가 아니라 "실수로 섞임" 방지 장치임을 구분해서 이해할 것.
- 예전에 있었던 `mcp_server/src/graphiti_mcp_server.py`에 대한 로컬 패치는 **내용을 알 수 없어
  복구 못 함**. 이번 재클론에서는 업스트림 자체에 reranker 폴백 로직이 이미 들어있어서
  당장은 패치 없이도 동작 확인됨(ADR 0001 참고). 추후 유사 에러 나오면 그때 다시 패치할 것.

## stdio idle-timeout 배포 + 구버전 잔존 프로세스 수동 정리 (2026-09-15, 이어서)

`mnsdb-weekly` OOM 사고(다른 세션, `spark-infra` handoff
`20260915-mnsdb-weekly-oom-oomscoreadjust.md` 참고) 조사 중 근본 원인 중 하나로
지목된 문제를 고쳤다: stdio 트랜스포트로 뜬 mcp_server 프로세스는 클라이언트가
stdin을 깔끔히 닫지 않으면 회수될 신호가 전혀 없어 세션이 끝나도 계속 살아남고,
Claude Code/Hermes 세션이 쌓일수록 중복 프로세스가 누적돼 결국 호스트 OOM으로
이어졌다.

- `cbe8fd1`/`c6e1d75`/`1acd845` — `IdleTimeoutWatchdog` 추가: MCP 도구 호출이
  `idle_timeout_seconds`(로컬 kure 스택은 600초) 동안 없으면 프로세스가 스스로
  종료한다. 클라이언트는 다음 도구 호출 시 재기동하는 게 전제. Opus 재검토에서
  두 가지 실제 버그(느린 호출 도중 강제종료, `add_memory` 백그라운드 큐 워커가
  활동으로 안 잡히던 것)를 잡아 `track_activity()` 컨텍스트매니저로 수정.
- **이 수정은 새로 뜨는 프로세스에만 적용된다** — 수정 반영 이전에 이미 떠 있던
  구버전 프로세스는 새 워치독 코드를 갖고 있지 않아 그대로 살아남는다. 실측:
  같은 날 19:5X경 진단 시점 기준 구버전 프로세스 **14개**가 여전히 떠 있었고
  (가장 오래된 건 08:42부터, 약 11시간), 전부 살아있는 부모(다른 Claude Code
  세션 9개 + Hermes 데몬 워치독 3개)를 갖고 있어 "고아 아님"으로 확인됐다 —
  즉 자동으로는 절대 안 죽고 각 부모 세션이 끝나야만 사라지는 상태였다.
- **JL 승인 하에 14개 전부 수동 종료** (`SIGTERM` 먼저 시도 → 대부분 무반응이라
  `SIGKILL`로 마무리). 부모가 살아있는 다른 세션들의 graphiti 도구 호출은
  일시적으로 끊기지만, 설계상 클라이언트가 다음 호출 때 새 코드로 재기동한다.
  종료 전/후 `free -h`: 사용 118Gi→111Gi, 가용 3.0Gi→10Gi로 회복 확인.
- **남은 일**: 이 수동 정리는 1회성이다. 재기동되는 새 프로세스는 idle-timeout이
  적용되므로 이론상 재누적되지 않아야 하는데, 실제로 600초 이상 idle 상태에서도
  스스로 안 죽는 사례가 있는지는 아직 관찰되지 않았다 — 다음에 프로세스 수가
  다시 두 자릿수로 쌓이면 idle-timeout 자체가 안 먹히는 것으로 보고 재조사할 것.

## 2026-09-20 update — session-sync repair, graphiti-core 0.30.2, stale MCP processes

> **Correction 2026-09-26:** the "healthy again" / "drains 25 files per run" statements below are wrong. Every run
> since 2026-06-22 was rejected by the MCP server; see the 2026-09-26 section at the end of this file.

Facts below were measured on 2026-09-20 unless noted.

**State**
- `mcp_server/uv.lock` pins graphiti-core **0.30.2** (commit `57a7680`, 3-line diff: version, sdist, wheel — no other
  package touched). The real venv reports 0.30.2. Verified first in a scratch copy (`uv sync`, import, `main.py --help`),
  then by a live `graphiti-session-sync` run that started a fresh MCP process on the new lock.
- `graphiti-session-sync.timer` (every 5 min) is healthy again since 2026-09-19 14:26 KST. Outage: last success
  2026-09-15 08:34, first failure 08:39, about 1,200 failed runs until the fix. Two stacked causes:
  1. The 2026-09-15 wipe deleted the untracked `run-mcp-local.sh`, but the unit drop-in `10-local-llm.conf` still pointed at
     it (`FileNotFoundError`). The rebuilt `run-mcp.sh` is already the all-local launcher (local vLLM 8012 + KURE 8002 +
     FalkorDB), so the drop-in was obsolete.
  2. After that, `exec uv` inside `run-mcp.sh` failed under systemd (`uv: not found`): the user-unit default PATH has no
     `~/.local/bin`. The launcher worked from Claude Code only because the interactive PATH has it.
- The fix is **host config, not in any repo**: `~/.config/systemd/user/graphiti-session-sync.service.d/` now holds
  `20-path.conf` (new; `Environment=PATH=/home/jl/.local/bin:/usr/local/bin:/usr/bin:/bin`) and
  `10-local-llm.conf.retired-20260919` (renamed, so systemd ignores it; rename back to undo). The active
  `50-dns-wait.conf` (pre-existing, DNS wait before start) is untouched. See ADR 0003.
- Session backlog drains 25 files per run; `once --dry-run` reported `pending=9` at ~14:30 on 2026-09-20.

**Not done / open**
- 8 live Claude Code sessions (parents alive, not orphans) still hold MCP processes started before the 0.30.2 bump
  (Documents 9/16, Documents/89900 9/17, six short-lived `handoff-docs-review` worktree sessions 9/19). They run 0.30.1 from
  memory and pick up 0.30.2 only when the session re-connects (`/mcp`) or restarts. The 0.30.1 -> 0.30.2 gap is a patch
  release and nothing is known to be broken.
- **Idle timeout looks ineffective** (not investigated): `config-local-kure.yaml` sets `idle_timeout_seconds: 600`, yet eight
  pre-bump MCP processes were older than a day (oldest etime 3d23h; the three sampled had only 19–61 CPU-seconds), and at
  least 14 graphiti MCP processes were alive in total. This is
  exactly the trigger the 2026-09-15 note above set ("if the count reaches double digits again, re-investigate"). Whether
  those processes were truly idle or kept alive by their parent sessions was not checked.
- `spark-infra` (`spark-update-manual`) now checks this stack: the MCP graphiti-core pin against PyPI and whether fork
  `main` contains the latest upstream release tag (spark-infra ADR 0056).

**Postmortem (blameless, facts only)**
- *Silent 4-day outage.* The launcher and its config were untracked, so the wipe removed them without trace, and the drop-in
  that referenced them survived. The memory note describing the 08-24 design was never re-verified after the wipe. Whether
  the failure alert fired for this unit was not checked.
- *A fix that only removed the first error.* Retiring the stale drop-in exposed the second failure (`uv: not found`) on the
  very next start. The 08-24 memory note had already recorded this exact PATH trap; the launcher rebuilt on 09-15 lost the
  protection it had accidentally had before (a `PATH` entry in `~/.hermes/.env`). `claude mcp list` showing Connected on
  09-15 proved the launcher works from an interactive shell, not from systemd. Re-run a rebuilt launcher under the
  service's environment before calling it done.
- *An overstated decision request.* The `pins.conf` mismatch was reported as "needs a decision about which side is
  canonical"; a diff of the non-comment rows showed identical pins and only header comments differed. Diff the substance
  before framing a difference as a decision. (Resolved by installing the repo copy on the host.)
- *Search noise.* A case-insensitive search for `ngc` matched `IOSchedulingClass`. Use word boundaries.

**JL 결정 필요**
1. 옛 코드(0.30.1)를 쥔 세션 8개를 언제 재연결할지 — 급하지 않으면 자연 종료를 기다려도 됨.
2. idle timeout 이 안 먹는 것으로 보이는 문제를 재조사할지(위 "Open").
3. `run-mcp.sh` 자체를 PATH 비의존으로 고칠지 — 지금은 소비자 유닛 쪽에서 우회했으므로 다른 유닛이 이 런처를 부르면 같은 실패가 재현된다(ADR 0003).

## 되돌리는 법

문제 생기면: `claude mcp remove graphiti-legal`, `systemctl --user disable --now kure-embed.service`,
`docker rm -f graphiti-falkordb` (볼륨은 `docker volume rm graphiti_falkordb_data`로 별도 삭제해야
지워짐 — 컨테이너만 지우면 데이터 남음).

## 2026-09-26 update — end-to-end review, thinking off, json_schema (ADR 0004)

Facts below were measured on 2026-09-26 unless noted.

**State**
- Temporal invalidation is now verified end to end: a contradicting episode sets `invalid_at` (= new event `valid_at`) and
  `expired_at` on the old edge. Two-episode latency fell from 211 s to about 38 s. Evidence and rejected alternatives: ADR 0004.
- Code: commits `859938a` (`extra_body` in schema/factory/test/config) and `351ee4b` (`json_schema`) on `main`. The running
  `graphiti-mcp.service` was restarted after the second config edit (systemd ActiveEnter 19:39:43 KST), so it runs this content.
- `graphiti-session-sync` (repo `~/coding/graphiti-session-sync`, not modified today) has **never ingested anything**: every row (5,767 when counted, 5,788 on 2026-09-27; the timer keeps adding failures)
  in `~/.local/share/graphiti-session-sync/state.sqlite3` carry `isError` (`add_memory` requires `episode_body`; the sync
  sends `body`), and it does not check `isError`, so it recorded them as ingested. FalkorDB has no `claude-code-sessions` graph.
  Two further reasons a field-name fix alone would still lose data: the sync starts a stdio MCP child and terminates it within
  5 s of `add_memory`, which only queues the episode; and the episode body is metadata only (sha256, sizes, counts).
- FalkorDB graphs: `default_db` and `_unassigned` empty; `temporal-verify-20260915` (3 nodes) and `...-probe` (empty) are old
  test leftovers. The shared MCP had 0 tool calls between 2026-09-24 and today's tests (nobody uses it yet).

**Not done / open**
- `get_episodes` returned 0 while the graph held the episodes (FalkorDB); not investigated. Poll the graph, not this tool.
- The queue drops a failed episode after logging (no retry) although the caller was told "queued".
- Entity types are Person/Organization/Event/Document/Location and no edge types; no legal-domain types yet.
- `graphiti-mcp.service` exits 143 on a normal `systemctl restart`, which triggers `OnFailure=unit-failure-alert@`
  (`SuccessExitStatus=143` missing). Not verified that a mail/reminder was actually produced.
- Old open items from 2026-09-20 (0.30.1 sessions, idle timeout, PATH-independent launcher) are unchanged.
- The untracked `.token-optimizer/` directory in this repo is a plugin artifact and was not committed.

**Postmortem (blameless, facts only)**
- *"Healthy" was read from exit codes.* The 2026-09-19/20 check counted `ingested` log lines and `exit 0`; those lines are printed
  after any reply, including an error reply. A check of the result (rows in the graph) would have caught it.
- *First fix attempt made things worse.* Turning thinking off alone (kept `json_object`) failed 4 of 4 episodes. Changing one
  setting at a time and reading the graph after each change found the cause in one round.
- *Wrong completion signal.* The first test polled `get_episodes`, which stays at 0, and waited 8 minutes for a condition that
  could not trigger. Querying FalkorDB directly showed the state at once.
- *Restart side effects.* A restart of the shared service ended 7 live client sessions and exit code 143 counts as a failure for
  `OnFailure`. Restart it only when the sessions can reconnect.
- *Secrets in the transcript.* A shell variable that held a `docker exec -e REDISCLI_AUTH=<pw>` command line printed the FalkorDB
  password when it failed with "command not found", and reading `~/.hermes/config.yaml` printed the vLLM api_key. Both are
  loopback-only. Use a wrapper script that reads the secret itself and never echoes it.

**JL 결정 필요**
1. `graphiti-session-sync` 처리: A) 타이머 중단(권장 — 페이로드가 메타데이터뿐이라 그래프 가치 없음), B) 오류 검사 + 공유 서버(8765)
   전송만 고쳐 유지, C) 세션 요약을 넣는 새 설계(목적·프라이버시 먼저 결정).
2. 이번 두 커밋을 fork `origin/main` 에 push 할지(머지 검토 후) — 이 문서와 함께 진행됨.
3. `temporal-verify-*` 테스트 그래프 2개 삭제 여부.
4. FalkorDB 비밀번호·vLLM api_key 회전 여부(대화 기록에 노출됨, loopback 전용).
5. `graphiti-mcp.service` 에 `SuccessExitStatus=143` 추가 여부.

## 2026-09-27 handoff — push blocked, session-sync decision (JL)

**Decision (JL, 2026-09-27):** `graphiti-session-sync` becomes **option C — a new pipeline that ingests real summarized
session content — but later**, not now. Options A (stop the timer) and B (repair plumbing only) were not chosen. Nothing was
changed in `graphiti-session-sync`, so its timer (`graphiti-session-sync.timer`, every 5 min) is **still running** and still
records false successes (5,788 rows, all `isError`). Whether to stop it in the meantime was not decided; stopping it loses
nothing (no row ever reached the graph) and is reversible (`systemctl --user disable --now graphiti-session-sync.timer`).

**Prerequisites for C** (decide before writing code; ADR first):
1. Purpose: what should the graph answer that memory files / `list_events` cannot? Without that, extraction has no target.
2. Privacy: session text can carry client data and case identifiers. Decide what may be sent (summary only? anonymised?) and
   the `group_id` scheme; ids allow ASCII alphanumerics, `-`, `_` only. The existing rule "no client real data until access
   control is settled" (ADR 0002) still applies.
3. Transport: use the shared streamable-HTTP server (127.0.0.1:8765), not a stdio child. `add_memory` only queues; a child
   killed 5 s later loses the queue.
4. Result check: treat a reply with `isError`, or a missing episode in the graph, as failure. Never record success from the reply
   alone. Poll FalkorDB, not `get_episodes` (returns 0 there).
5. Throughput: ~13-25 s per episode with thinking off (ADR 0004), one worker per group; size batches accordingly.
6. Failure handling: the queue drops a failed episode after logging (no retry); C needs its own retry/dead-letter list.

**Push status (unresolved):** local `main` = `36a889b` plus the commit that carries this section; `origin/main` = `c9d6cda`.
The local CI gate rejected the push at step `ruff-check` (exit 2): `ruff` cannot create `.ruff_cache` in the read-only checkout
(run `2caffb728acd4ebe8b53fc9d534bbe69`, log `logs/000.log` under `~/.local/state/internal-ci/push-gate-runs/`). Cause is in
`~/coding/internal-ci/profiles/graphiti-lint.json` (no `--no-cache`); the fix needs a new profile digest in
`repository-registry.json`. A request was sent on 2026-09-27 to the internal-ci session (peer `npbhtx27`, session "HANDOFF 문서
검토 및 미해결 항목 정리"); the peer send succeeded, the session-message send was reported undelivered, and there was no reply
yet (that session was idle; idle sessions are not woken by messages). **Next step:** check `git -C ~/coding/internal-ci log`
for a graphiti-lint change; if none, ask JL to nudge that session. When the gate passes: the Opus approval recorded on
2026-09-26 covers `859938a..36a889b` only. This commit changes HANDOFF.md only, but `--begin`/review must be redone for the
new HEAD before `git push origin main`, then compare `git ls-remote origin main` with `git rev-parse HEAD`.

**Other open items (unchanged):** `get_episodes` returns 0 on FalkorDB; queue drops failed episodes; no legal-domain entity or
edge types; `graphiti-mcp.service` exits 143 on a normal restart and fires `OnFailure` (`SuccessExitStatus=143` missing);
`temporal-verify-20260915*` test graphs still present; FalkorDB password and vLLM api_key appeared in a 2026-09-26 transcript
(vLLM listens on 0.0.0.0:8012 behind a Bearer key, so "loopback only" was wrong for it; both keys rotated 2026-09-27, see below).

**JL 결정 필요**
1. 세션 동기화 타이머를 C 착수 전까지 멈춰 둘지(멈춰도 잃는 것 없음, 되돌리기 쉬움).
2. C 의 목적·프라이버시 범위(위 선행조건 1·2) — 설계 착수 시 문과생 브리프로 먼저 정리.
3. 나머지(테스트 그래프 삭제, 키 회전, SuccessExitStatus=143)는 이전 항목 그대로.

## 2026-09-27 execution — remaining decisions carried out (advice: Opus + Sol/Codex, read-only)

Both advisors agreed on every item except the ruff step scope; the measured result (Opus reproduced `format --check` exit 2
in a write-protected clone) was adopted over Sol's "check only".

| Item | Done | Evidence |
|---|---|---|
| Stop `graphiti-session-sync.timer` | `disable --now`; state DB moved to `~/.local/share/graphiti-session-sync/state.sqlite3.poisoned-20260927` (kept as the future backfill list; a live DB would make a revived sync skip every file) | `is-enabled` = disabled, no timer listed |
| Test graphs | `temporal-verify-20260915` and `...-probe` deleted; `default_db` and `_unassigned` kept (configured DB name and default-group sentinel) | `GRAPH.LIST` = 2 graphs, `DBSIZE` 4; pre-delete backup `backups/falkordb-backup-20260927.tgz` (gitignored; taken before the deletion, so it still holds the two test graphs; the 09-15 tarball predates them) |
| FalkorDB password | rotated (alphanumeric, `~/.hermes/.env`, container recreated with same volume via `mcp_server/docker/run-falkordb.sh`), graphiti-mcp restarted | new PONG, old rejected, unauthenticated NOAUTH, graph list intact, `add_memory` smoke wrote 2 entities |
| vLLM api key | rotated in `~/.config/qwen38/api-key`, `~/.hermes/config.yaml` (7 places) and its 2026-09-25 backup; vLLM unit restarted (4 min 18 s), then hermes-gateway, hermes-webui, hermes-standalone-webui, dsh-web, graphiti-mcp | `/v1/models` 200 with new key, 401 without; graphiti `add_memory` smoke through the LLM succeeded; no 401 in consumer logs. Mac: no reference to Spark 8012. Hostinger: no `~/.hermes` for the ssh user and no reference found; not exhaustively verified |
| `graphiti-mcp.service` exit 143 | `SuccessExitStatus=143` and `Restart=always` in `spark-infra/systemd/graphiti-mcp.service` (local commit `363d416`, not pushed: spark-infra `main` is 10 commits ahead of origin with an unrelated foreign-commit block) and installed | `systemctl --user show` reports both; `Restart=always` because 143 as "success" would otherwise leave the service down after a stray SIGTERM to the child |
| CI gate | `internal-ci` change to `profiles/graphiti-lint.json` (`--no-cache` on both ruff steps) + registry digest, run/gate/merge from the trusted checkout, Opus APPROVE, pushed as `internal-ci` `35a6b2d` (remote SHA compared), trusted checkout and `trusted.sha` rebaselined to that SHA (no `git pull`) | profile run on graphiti-src `d3cfec4` inside the bwrap sandbox: ruff-check and ruff-format passed |

Still open: option C (content-summarising session sync) is deferred by JL; `spark-infra` inventory row for the sync is
being corrected by that repo's session (peer request sent); `kure-embed.service` has `OnFailure=` in `[Service]` instead
of `[Unit]` (systemd ignores it, so its failure alert never fires) — unfixed, other repo.

**Publishing an `internal-ci` change (worked 2026-09-27):** two clean clones (candidate, target); from the trusted checkout run
`python3 -m internal_ci run` (run root must be mode 0700) with `profiles/internal-ci-gate.json`, then `gate`, then `merge`
(fetch the candidate object into the target clone first, otherwise `fast_forward_unavailable`); review lock on the target
clone, Opus verdict, `git -C <literal path> push origin main`; then `fetch` + `checkout --detach <sha>` in
`~/.local/share/internal-ci/push-gate/trusted` and write the SHA to `trusted.sha`.

## 2026-10-19 update — secrets moved out of ~/.hermes (Spark Hermes removed)

- Spark Hermes and `~/.hermes` were removed on 2026-10-19 (JL decision). `df698a3` (on
  `origin/main`, Opus-approved) makes `mcp_server/run-mcp.sh` read `FALKORDB_PASSWORD` from
  `~/.config/graphiti/falkordb.env` and the vLLM key from `~/.config/qwen38/api-key`;
  `mcp_server/docker/run-falkordb.sh` reads the same env file. Both files are mode 600.
- The `~/.hermes/.env` / `~/.hermes/config.yaml` mentions in the sections above are history; the
  current locations are the two files named here.
- Verified: `graphiti-mcp.service` restarted on the new paths and stayed running; a missing file
  makes either script exit non-zero (measured with `HOME=/nonexistent` by the reviewer).
- Publication scope: `df698a3` only; originally committed by the session that removed Hermes,
  published by its follow-up session `f79a3514`.
- Not done: `~/.config/systemd/user/graphiti-session-sync.service` (the retired v1 unit, static,
  timer disabled) still sets `HERMES_HOME`; it does not run.

## 2026-10-20 update — delete_episode fixed, upstream merge planned (ADR 0005)

- `delete_episode` raised `TypeError` in production since 2026-09-28: 41bb660 changed both the in-tree `graphiti_core`
  (`remove_episode` gained `group_id`) and the MCP tool (passes `group_id=`), but production runs the PyPI 0.30.2
  `remove_episode(episode_uuid)`, which has no `group_id`. Fixed in `aa4cccd` with upstream's
  `_driver_for_group` / `_client_for_group`; Opus gate APPROVE, internal-ci passed, pushed, `graphiti-mcp` restarted
  21:58 KST.
- Production check: `add_memory` into throwaway group `delete-verify-20261020` (processed in 9 s), `delete_episode` with
  the uuid read from FalkorDB -> success; graph went from 3 nodes + 3 edges to 0; `GRAPH.DELETE` dropped the empty graph.
  Scripts and logs: `session-work/20261020-delete-episode/` (local only, excluded from git).
- Still wrong for non-default groups (fixed upstream by #1926, comes with the merge): `get_episodes` (returned nothing for
  the stored episode above), `clear_graph`, `summarize_saga` use the default graph.
- Caution: installed core 0.30.2 `remove_episode` deletes facts whose first episode is the removed one even when later
  episodes restated them. Upstream fix #2025 is in no release yet.
- Merge plan, conflicts (5 files against upstream `3cc723c`), protections to keep, and the checks a later graphiti-core
  update needs: `decisions/0005-upstream-merge-plan-fork-first-core-later.md`.

### JL 결정 필요

- ADR 0005 순서(포크 병합 먼저, graphiti-core 는 0.30.2 유지 후 별도 갱신)로 업스트림 병합을 실행할지.
- 병합 시 stdio idle watchdog 처리: MCP SDK 2.x 공개 훅으로 옮길지, 운영이 전부 HTTP 이므로 제거할지
  (stdio 사용자는 비활성 v1 session-sync 하나뿐).

## 2026-10-20 update (later) — upstream merged, idle watchdog removed (ADR 0005 executed)

- JL approved ADR 0005 and the watchdog removal. Upstream `3cc723c` merged into the fork: MCP SDK 2.2.0, group routing
  for every tool, graphiti-core still 0.30.2. Details, checks and evidence: ADR 0005 "Execution".
- `get_episodes`, `clear_graph`, `summarize_saga` now work on non-default groups (live sweep 18/18).
- The stdio idle timeout no longer exists; production is HTTP only (`graphiti-mcp.service`).
- Pre-merge FalkorDB copy: `/home/jl/Documents/graphiti-falkordb-snapshots/20261020-pre-merge/`.
- Still open: graphiti-core update (ADR 0005 step 3 checklist), preferably to the first release with #2025.


## 2026-10-20 Codex continuation — core 0.31.1 validated and lock promoted

- ADR 0005 step 3 validation is now recorded in its "Step 3 validation" section:
  fresh verified RDB plus restore drill, index construction on the copy, nine fixed
  read comparisons, 88 installed-wheel unit tests, synthetic consumer/CRUD tools and
  direct-edge temporal sweeps (19/19 current and candidate).
- mcp_server's lock selects PyPI graphiti-core 0.31.1; MCP stays 2.2.0. Existing v2
  consumer code needs no SDK migration. The source milestone precedes independent
  Sol review, protected push and runtime activation; the local live closeout is
  `session-work/20261020-core-followup/CORE-FOLLOWUP-v2.md`.
- Known pre-existing limitation remains: v0.31.1 excludes #2025. Deleting a real
  episode may delete a fact restated by a later episode. No real graph was used for
  destructive testing. Await a release containing the fix before claiming it solved.
- Backup and rollback procedure: ADR 0005. Production volume restoration was not
  performed. Existing worktrees and unrelated local files were preserved; spark-infra
  writes belong to the separate integration chat.


## 도구·훅 이상 (별도 진행)

### 2026-10-20 23:52 KST — Codex push workdir 전달 제약 (1회, 완화)

- 런타임/도구: Codex, `functions.exec` -> `tools.exec_command` / PreToolUse merge review hook.
- 정확한 입력: `{"cmd":"git push origin main","workdir":"/home/jl/coding/graphiti-src","yield_time_ms":1000,"max_output_tokens":2000}`.
- 거부 원문:

  ```text
  Command blocked by PreToolUse hook: 머지 검토 게이트(Opus/Sol)[push -> main]: Codex hook은 exec_command의 실제 workdir를 전달하지 않아 session cwd의 승인을 사용할 수 없다. 직접 'git -C /절대/저장소 ...'로 대상을 명시할 것.

  이 Bash 호출의 명령은 하나도 실행되지 않았다 — 거부는 호출 전체에 걸린다. 앞부분이 돌았다고 가정하지 말 것.. Command: git push origin main
  ```

- 실측한 대체 수단: `git -C /home/jl/coding/graphiti-src push --dry-run origin main`
  (동일 workdir, yield_time_ms=1000, max_output_tokens=2000) exit 0. 검토/CI 훅은 유지됐고
  91e508be에 대한 internal-ci 실행 `47239e209ef84794a0fe8d54f64b2d32`가 수행됐다.
  `--dry-run`이므로 원격 반영 증거가 아니다. 실제 push도 절대경로 `git -C` 형식을 쓴다.
- 가설: [추정] PreToolUse가 현재 도구의 workdir 필드를 저장소 탐지에 반영하지 못한다.
  훅 원인 조사·수정은 이 작업에서 하지 않는다. 상태: 완화, 별도 작업에서 재현/조사 필요.
- 이 문서만 바뀌므로 설치 wheel/설정/스냅샷/시험 입력에 의존한 88 tests와 live 검증은
  재사용한다. 새 SHA의 독립 검토와 exact-SHA CI는 다시 수행한다.
