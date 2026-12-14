#!/usr/bin/env python3
"""room.json 협업 증거 검사 (원장 A6).

Dark Factory는 '좌석 3개 이상 + 에이전트 협업'을 채점한다. 채점 근거는 룸 세션 export(room.json)다.
이 검사는 스펙 공개 전에도 쓸 수 있는 일반형 계약이다.

검사
  R1 JSON이 읽히고 메시지 목록을 찾을 수 있음(구조가 달라도 흔한 키를 따라간다)
  R2 서로 다른 좌석(발신자) 3개 이상
  R3 **양방향**: A→B와 B→A가 모두 있는 좌석 쌍 1개 이상(한쪽 지시만 있으면 협업이 아니다)
  R4 단계 증거: 메시지가 2개 이상의 서로 다른 '단계/작업' 표기를 포함하거나, stage 폴더가 2개 이상

사용: python3 verify/check_room.py room.json [--min-seats 3]
종료 코드: 0 통과 / 1 경고 / 2 실패
"""
import argparse
import json
import re
import sys
from pathlib import Path

MSG_KEYS = ("messages", "events", "turns", "log", "history")
FROM_KEYS = ("from", "sender", "author", "user", "speaker", "agent", "seat", "name")
TO_KEYS = ("to", "recipient", "target", "receiver")


def find_messages(obj):
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict):
        for k in MSG_KEYS:
            if isinstance(obj.get(k), list):
                return obj[k]
        for v in obj.values():
            if isinstance(v, list) and v and isinstance(v[0], dict):
                return v
    return []


def who(msg, keys):
    for k in keys:
        v = msg.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip().lstrip("@")
        if isinstance(v, dict):
            for kk in ("name", "id", "handle"):
                if isinstance(v.get(kk), str) and v[kk].strip():
                    return v[kk].strip().lstrip("@")
    return None


def text_of(msg):
    for k in ("text", "content", "message", "body"):
        v = msg.get(k)
        if isinstance(v, str):
            return v
        if isinstance(v, dict) and isinstance(v.get("content"), str):
            return v["content"]
    return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--min-seats", type=int, default=3)
    ap.add_argument("--min-stages", type=int, default=2)
    a = ap.parse_args()
    p = Path(a.path)
    if not p.exists():
        print(f"[FAIL] R1 파일 없음: {p}")
        return 2
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"[FAIL] R1 JSON 파싱 실패: {e}")
        return 2

    msgs = [m for m in find_messages(data) if isinstance(m, dict)]
    if not msgs:
        print("[FAIL] R1 메시지 목록을 찾지 못함 — 룸 export 구조 확인 필요")
        return 2

    seats, pairs, stages = set(), set(), set()
    for m in msgs:
        f, t = who(m, FROM_KEYS), who(m, TO_KEYS)
        if f:
            seats.add(f)
        if f and t:
            pairs.add((f, t))
        txt = text_of(m)
        for s in re.findall(r"stage[\s\-_]*(\d+)", txt, re.I):
            stages.add(s)
        for s in re.findall(r"단계\s*(\d+)", txt):
            stages.add(s)

    fails, warns = [], []
    if len(seats) < a.min_seats:
        fails.append(f"R2 좌석 {len(seats)}개 — 최소 {a.min_seats}개 필요({', '.join(sorted(seats)) or '없음'})")

    bilateral = [(x, y) for (x, y) in pairs if (y, x) in pairs and x != y]
    if not bilateral:
        warns.append("R3 양방향 대화 쌍이 없음 — 한쪽 지시만 남았다")
    if len(stages) < a.min_stages:
        warns.append(f"R4 단계 표기가 {len(stages)}개뿐 — 단계별 증거가 부족할 수 있음")

    print(f"# room.json 협업 증거 — {p.name}")
    print(f"- 메시지 {len(msgs)}건 · 좌석 {len(seats)}개({', '.join(sorted(seats))}) · 양방향 쌍 {len(bilateral)} · 단계 표기 {sorted(stages) or '없음'}")
    for f in fails:
        print(f"[FAIL] {f}")
    for w in warns:
        print(f"[WARN] {w}")
    if fails:
        print("\n판정: 실패 — 에이전트 협업 증거로 쓸 수 없다")
        return 2
    print("\n판정: 통과" + (" (경고 있음)" if warns else ""))
    return 1 if warns else 0


if __name__ == "__main__":
    sys.exit(main())
