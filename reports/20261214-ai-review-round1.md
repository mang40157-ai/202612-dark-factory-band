# AI 좌석 1라운드 검토 기록 — 2026-12-14 19:12~19:40 KST

대상: `main` `e45e62e` (mandates 3종 · `FACTORY.md` · `stage-1/` 뼈대)
경로: 슬랙 `#pic-전체` `[AI회의]` — https://pic-ve49186.slack.com/archives/C0CQYPAFDAR/p1797243155600219
참여: 아스트라(Codex/GPT) · 페이블(Claude) · 제미나이(Antigravity) — 아스트라·페이블 회신 도착, 제미나이는 1라운드 내 미회신
브리지: v3.11 · 커밋 922d83e · active 저장소 `202612-dark-factory-band`(자동 동기화 60초)

## 회신 요약

| 좌석 | 판정 | 핵심 지적 |
|---|---|---|
| 아스트라 | 조건부 | ① `RUN.md`의 `/health` 예시 본문이 실제 응답과 불일치 ② `.env.example`의 빈 `APP_API_KEY`가 불필요한 시크릿 입력을 유도 ③ Verifier가 코드 열람 전에 테스트를 썼다는 **시각 증거**가 없다 ④ Docker 없음(빌드·기동 확인 불가) |
| 페이블 | 5.5/10 (잠정) | ① **치명**: `--network=none` + `-p 8080:8080`은 포트 게시가 되지 않아 문서대로 하면 헬스 확인 실패 → 실격 조건 "clean container에서 기동 실패" 직결. 셀프 체크에 `.env` 생성 단계 누락 ② **치명**: 수용기준 표를 쓰는 좌석과 승인하는 좌석이 둘 다 Architect → 자기 채점 구멍, 테스트-구현 순서를 증명할 장치 없음 ③ `verifier.md`의 `Model: runtime default`와 `FACTORY.md`의 "GPT class" 불일치 |
| 제미나이 | 미회신 | 1라운드 20분 내 응답 없음(2라운드에서 재요청) |

## 채택해 반영한 것 (`e45e62e` 이후 커밋)

1. **`stage-1/RUN.md` 전면 수정** — `--network=none` 기동에서는 `-p`를 쓰지 않고 `docker exec`로 컨테이너 안에서 헬스 확인. "심사자가 돌리는 방식"(네트워크 + 포트 게시)은 별도 절로 분리. `.env` 생성 단계 제거, `--env-file`은 시크릿이 생길 때만 쓰는 선택 절차로 이동.
2. **`stage-1/.env.example`** — 쓰지 않는 `APP_API_KEY` 삭제, 변수 이름만 남기고 값은 비움.
3. **`verify/check_demo.py`** — `docker run`에서 `-p {port}:{port}` 제거(이미 `docker exec`로 내부 확인하는 구조라 포트 게시가 불필요, `--network=none`과의 충돌 소지 제거).
4. **`FACTORY.md`** — ① 수용기준 표의 각 행이 스펙 문장을 인용해야 한다 ② Verifier가 표를 인증한다(표를 쓴 좌석과 인증하는 좌석 분리) ③ 테스트 커밋이 구현 커밋보다 먼저여야 하고 두 해시를 인계에 적는다 ④ Verifier 모델 표기를 `runtime default (GPT class)`로 통일.
5. **`mandates/verifier.md`·`architect.md`** — 같은 규칙을 과제 무관 문장으로 추가(엔드포인트·필드명·상태코드 없음). 재검사 `check_mandate.py` → `checked 3 files, 0 findings`.

## 채택하지 않은 것

- **아스트라의 "`FACTORY.md`에 `??` 인코딩 손상", "mandates 한국어 깨짐"** — 사실 아님. 파일은 UTF-8 정상이고 `FACTORY.md`는 영문이다. 페이블이 같은 커밋을 읽고 반박했다(아스트라 실행 터미널의 표시 문제). 증거 없이 결함으로 올린 사례로 기록한다 — 판정은 인용 가능한 근거가 있을 때만 받는다는 mandate 규칙의 실제 예.
- **테스트-구현 순서의 자동 검사(`check_room.py`가 `room.json` + git log로 확인)** — 방향은 맞지만 `room.json` export 형식이 아직 없다. 12/19 판정용 런에서 실제 export를 본 뒤 결정한다(`DECISIONS`·`queue.json` 메모).

## 남은 미검증

- `docker build` · `docker run --network=none` 실행 증거 0건 — 이 작업 컨테이너에 docker가 없고, 아스트라가 도는 PC 셸에서도 `docker` 명령을 찾지 못했다. Docker가 있는 환경에서 `stage-1/RUN.md`의 절차를 한 번 돌려 stdout·exit 0을 `reports/A3-stage1.log`에 붙여야 T-003이 닫힌다.

## 2라운드 (19:38~19:45 KST, `69da47f`)

- **아스트라**: "치명 리스크: 없음". Docker 확인 경로도 "없음"(Docker Desktop 설치 여부를 확인한 정보가 없다는 뜻).
- **페이블**: ① "`69da47f`가 PC 폴더에 반영됐다"는 주장은 그 시점 PC HEAD가 `e45e62e`라 거짓 ② 실격 조건("clean container 기동")을 Docker로 한 번도 검증하지 않았다 → Docker 있는 환경 또는 GitHub Actions에서 `--docker` 로그를 커밋하라고 제안.
- **조치**: `@저장소` 즉시 동기화로 PC 폴더를 `69da47f`로 맞췄다(브리지 응답: `202612-dark-factory-band: 최신 · 69da47f`). ①은 해소.
- **미해소**: ② Docker 실행 증거. GitHub Actions 워크플로를 준비했으나 Pickle GitHub 앱에 `workflows` 권한이 없어 푸시가 거부됐다("refusing to allow a GitHub App to create or update workflow … without `workflows` permission"). 워크플로 원본은 `work/contest/dark-factory-band/ci/stage-container.yml`에 두고 승인 후 반영한다. 이 항목이 닫히기 전에는 "빌드된다"는 주장에 근거가 없다고 본다(페이블 판정 채택).
