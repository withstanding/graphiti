# CONTEXT — 이 포크에서 알아야 할 것

> 문서 버전 v2 — 2026-12-29

getzep/graphiti 의 포크다. 로컬 모델과 FalkorDB 로 Graphiti MCP 서버를 돌린다.
설치 순서는 [LOCAL_SETUP.md](LOCAL_SETUP.md), 현재 상태는 [HANDOFF.md](HANDOFF.md), 결정 이유는
[decisions/](decisions/)에 있다. **공개 저장소이므로** 호스트 주소, 자료 내용, 사고 기록은 적지 않는다.

## 저장소 관계

- `origin` 은 `withstanding/graphiti`, `upstream` 은 `getzep/graphiti`(push 를 `DISABLED` 로 등록, 받기 전용)다.
- 우리 것은 `LOCAL_SETUP.md`, `CONTEXT.md`, `HANDOFF.md`, `decisions/`, `mcp_server/run-mcp.sh`,
  `mcp_server/config/config-local-kure.yaml`, `mcp_server/docker/run-falkordb.sh`, `mcp_server/observability/` 와
  `mcp_server/src/` 의 일부 수정이다. `origin` 에만 push 한다.
- 임베딩 서버는 `graphiti-eval`, 상시 실행 유닛은 `spark-infra`, 세션 기록 연동과 운영 기록은
  `graphiti-session-sync` 에 있다. 세 저장소는 비공개다.

## 스택

- LLM: 로컬 OpenAI 호환 서버. 모델 이름과 주소는 `config-local-kure.yaml` 이 정본이다.
- 임베딩: KURE-v1(1024차원). DB: FalkorDB(Docker 볼륨 `graphiti_falkordb_data`).
- MCP 서버: HTTP 하나를 여러 클라이언트가 함께 쓴다. 인증이 없으므로 `127.0.0.1` 에만 연다(ADR 0002).
- 비밀값: `~/.config/graphiti/falkordb.env`, `~/.config/local-llm/api-key`. 저장소에 넣지 않는다.

## group_id

모든 호출에 `group_id`(또는 `group_ids`)를 적는다. 생략하거나 비우면 오류가 난다(ADR 0006). ASCII 영숫자와
`-`, `_` 만 쓸 수 있다(`graphiti_core/helpers.py` 의 `validate_group_id`).
