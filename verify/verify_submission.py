#!/usr/bin/env python3
"""Dark Factory BAND 제출 준비 검사 — 실격 3종 + 필수 5종에 직접 연결된 것만 본다.

페이블 지적(2026-12-13 회의): 게이트를 4개 다 자동화하려다 MVP 시간을 잡아먹지 말고,
실격으로 끝나는 것 하나에 걸어라. 이 스크립트가 그 하나다.

검사 항목 (2026-12-13 F1 확장: 필수 5종 + mandate grep)
  D0 mandate 3종       : mandates/*.md 좌석 3석 이상
  D1 mandate 오염      : check_mandate.py 재사용(과제 고유명·엔드포인트·필드명·단정 표현)
  D1b 과제 용어        : --task-terms 파일의 단어가 mandate에 있으면 실격 위험
  D2 FACTORY.md        : 공장 구조(좌석·단계·인계) 문서
  D3 room.json         : 룸 export + 좌석 3석(가능하면 check_room.py로 양방향 인계까지)
  D4 stage-N/RUN.md    : 단계 폴더마다 RUN.md·Dockerfile
  D5 영상·PDF          : 영상 5분·300MB 이하(룸 녹화 포함은 사람 확인), PDF 50MB 이하
  D6 클린 컨테이너     : --docker로 docker build/run(--network=none)까지

사용:
  python3 verify/verify_submission.py --root . [--docker] [--task-terms task_terms.txt]

종료 코드: 0 = 제출 가능, 2 = 실격 위험 또는 누락. 경고(WARN)는 코드에 영향 없음.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

OK, WARN, FAIL = "OK", "WARN", "FAIL"
VIDEO_MAX_MB, VIDEO_MAX_SEC, PDF_MAX_MB = 300, 300, 50


def run_mandate_check(root: Path, task_terms):
    files = sorted(p for p in (root / "mandates").glob("*.md") if not p.name.startswith("_"))
    if not files:
        return FAIL, "mandates/*.md 없음"
    if len(files) < 3:
        return FAIL, f"mandates {len(files)}개 — 좌석 3석 이상 필요"
    notes = [f"{len(files)}개"]
    checker = root / "check_mandate.py"
    if not checker.exists():
        notes.append("check_mandate.py 없음 — 오염 검사는 눈으로 확인")
    else:
        proc = subprocess.run([sys.executable, str(checker), *map(str, files)],
                              capture_output=True, text=True, timeout=60, cwd=str(root))
        if proc.returncode != 0:
            head = (proc.stdout or "").strip().splitlines()[:5]
            return FAIL, "오염 의심 — " + " | ".join(head)
        notes.append("오염 0건")
    if task_terms:
        hits = []
        for f in files:
            text = f.read_text(encoding="utf-8", errors="replace")
            for n, line in enumerate(text.splitlines(), 1):
                for term in task_terms:
                    if term and term.lower() in line.lower():
                        hits.append(f"{f.name}:{n}: {term}")
        if hits:
            return FAIL, "과제 용어 유입 — " + " | ".join(hits[:5])
        notes.append(f"과제 용어 {len(task_terms)}개 없음")
    else:
        notes.append("과제 용어 목록 없음(--task-terms)")
    return OK, " · ".join(notes)


def check_factory(root: Path):
    cands = [p for p in root.rglob("FACTORY.md") if ".git" not in p.parts]
    if not cands:
        return FAIL, "FACTORY.md 없음"
    f = max(cands, key=lambda p: p.stat().st_size)
    size = f.stat().st_size
    if size < 200:
        return FAIL, f"{f.relative_to(root)}이 {size}B — 공장 구조 설명이 필요"
    return OK, f"{f.relative_to(root)} ({size}B)"


def check_room(root: Path):
    cands = list(root.rglob("room*.json"))
    if not cands:
        return FAIL, "room.json 없음(룸 세션 다운로드 필요)"
    big = max(cands, key=lambda p: p.stat().st_size)
    size = big.stat().st_size
    if size < 50:
        return FAIL, f"{big.name}이 비어 있음({size}B)"
    try:
        data = json.loads(big.read_text(encoding="utf-8"))
    except Exception as e:
        return FAIL, f"{big.name} JSON 파싱 실패: {e}"
    seats = None
    if isinstance(data, dict):
        for key in ("seats", "participants", "agents", "members"):
            if isinstance(data.get(key), list):
                seats = len(data[key])
                break
    note = f"{big.relative_to(root)} ({size}B" + (f", {seats}석)" if seats else ")")
    if seats is not None and seats < 3:
        return FAIL, f"{big.name} 좌석 {seats}석 — 3석 이상 필요"
    checker = root / "verify/check_room.py"
    if checker.exists():
        proc = subprocess.run([sys.executable, str(checker), str(big), "--min-seats", "3"],
                              capture_output=True, text=True, timeout=60, cwd=str(root))
        if proc.returncode == 2:
            return FAIL, "check_room.py 반려 — " + (proc.stdout or "").strip().splitlines()[-1:][0]
        note += " · 양방향 인계 확인"
    return OK, note


def _ffprobe_duration(path: Path):
    if not shutil.which("ffprobe"):
        return None
    try:
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(path)],
            capture_output=True, text=True, timeout=60).stdout.strip()
        return float(out)
    except Exception:
        return None


def check_video(root: Path):
    vids = [p for p in root.rglob("*") if p.suffix.lower() in (".mp4", ".webm") and p.is_file()]
    if not vids:
        return FAIL, "영상(.mp4/.webm) 없음 — 룸 녹화가 들어간 5분 이하 영상 필요"
    v = max(vids, key=lambda p: p.stat().st_size)
    mb = v.stat().st_size / (1024 * 1024)
    if mb > VIDEO_MAX_MB:
        return FAIL, f"{v.name}이 {mb:.0f}MB ({VIDEO_MAX_MB}MB 초과 — 업로드 거부)"
    sec = _ffprobe_duration(v)
    if sec is None:
        return WARN, f"{v.name} ({mb:.0f}MB) — 길이 확인 불가(ffprobe 없음), 5분 이하인지 사람이 확인"
    if sec > VIDEO_MAX_SEC:
        return FAIL, f"{v.name}이 {sec / 60:.1f}분 (5분 초과)"
    return OK, f"{v.name} ({sec / 60:.1f}분, {mb:.0f}MB)"


def check_pdf(root: Path):
    pdfs = [p for p in root.rglob("*.pdf") if p.is_file() and ".git" not in p.parts]
    if not pdfs:
        return FAIL, "PDF 발표자료 없음 — 50MB 이하 PDF 필요"
    p = max(pdfs, key=lambda x: x.stat().st_size)
    mb = p.stat().st_size / (1024 * 1024)
    if mb > PDF_MAX_MB:
        return FAIL, f"{p.name}이 {mb:.0f}MB ({PDF_MAX_MB}MB 초과)"
    return OK, f"{p.name} ({mb:.1f}MB)"


def check_stages(root: Path, docker: bool):
    stages = sorted(p for p in root.glob("stage-*") if p.is_dir())
    if not stages:
        return FAIL, "stage-*/ 폴더 없음"
    problems = []
    for st in stages:
        if not (st / "Dockerfile").exists():
            problems.append(f"{st.name}: Dockerfile 없음")
        if not (st / "RUN.md").exists():
            problems.append(f"{st.name}: RUN.md 없음")
        elif (st / "RUN.md").stat().st_size < 20:
            problems.append(f"{st.name}: RUN.md가 비어 있음")
        if (st / ".git").exists():
            problems.append(f"{st.name}: 중첩 .git(clone에서 빈 폴더가 됨)")
    if problems:
        return FAIL, " | ".join(problems[:4])
    if not docker:
        return WARN, f"{len(stages)}단계 파일은 있음 — 클린 컨테이너 기동은 --docker로 확인"
    if not shutil.which("docker"):
        return WARN, "docker 미설치 — 이 PC에서 컨테이너 검증 불가(사람 확인 필요)"
    last = stages[-1]
    build = subprocess.run(["docker", "build", "-t", "df-verify", str(last)],
                           capture_output=True, text=True, timeout=900)
    if build.returncode != 0:
        return FAIL, f"{last.name} docker build 실패: {(build.stderr or '').strip().splitlines()[-1:] or ''}"
    run = subprocess.run(["docker", "run", "--rm", "--network=none", "df-verify", "true"],
                         capture_output=True, text=True, timeout=300)
    if run.returncode != 0:
        return FAIL, f"{last.name} 컨테이너 기동 실패(아웃바운드 차단 상태)"
    return OK, f"{last.name} build·run 통과(--network=none)"


def load_terms(path):
    if not path:
        return []
    p = Path(path)
    if not p.exists():
        return []
    return [ln.strip() for ln in p.read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.strip().startswith("#")]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--docker", action="store_true")
    ap.add_argument("--task-terms", default="")
    a = ap.parse_args()
    root = Path(a.root).resolve()

    checks = [
        ("D0/D1 mandates 3종·오염", *run_mandate_check(root, load_terms(a.task_terms))),
        ("D2 FACTORY.md", *check_factory(root)),
        ("D3 room.json", *check_room(root)),
        ("D4 stage-N/RUN.md", *check_stages(root, a.docker)),
        ("D5 영상", *check_video(root)),
        ("D5 PDF", *check_pdf(root)),
    ]
    print(f"# Dark Factory 제출 준비 — {root}\n")
    fails = warns = 0
    for name, status, detail in checks:
        print(f"[{status}] {name}: {detail}")
        if status == FAIL:
            fails += 1
        elif status == WARN:
            warns += 1
    print(f"\n판정: {'제출 가능' if fails == 0 else f'실격 위험 {fails}건'} (경고 {warns})")
    return 0 if fails == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
