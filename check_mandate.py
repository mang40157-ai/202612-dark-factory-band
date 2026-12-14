#!/usr/bin/env python3
"""과제 특정 내용이 mandate에 새어 들어갔는지 검사한다.

Starfield Labs mandate 튜토리얼이 설명하는 네 종류를 검사한다.
  1) 엔드포인트 경로      예: /v1/orders/{id}
  2) HTTP 상태 코드        예: HTTP 500, 404 error
  3) 코드 필드명           예: `order_total`, `orderTotal`
  4) 최상급·단정 표현      예: 최고, 완벽, 유일, 무조건, 절대

네 섹션(## Owns / ## Picks up work / ## Passes work on / ## Says no when)이
빠졌는지도 함께 본다. 문제가 없으면 exit 0, 있으면 exit 1.

사용: python3 check_mandate.py mandates/*.md
"""
import re
import sys

SECTIONS = ["## Owns", "## Picks up work", "## Passes work on", "## Says no when"]

CHECKS = [
    ("endpoint", re.compile(r"(?<![\w`])/[a-zA-Z][\w\-]*/[^\s,)]*")),
    ("endpoint", re.compile(r"\{[a-z][a-z0-9_]+\}")),
    ("status", re.compile(r"HTTP\s*[1-5]\d\d\b")),
    ("status", re.compile(r"\b[45]\d\d\b\s*(error|에러|오류)", re.IGNORECASE)),
    ("field-name", re.compile(r"`[a-z0-9]+_[a-z0-9_]+`")),
    ("field-name", re.compile(r"`[a-z]+[A-Z][a-zA-Z]*`")),
    ("field-name", re.compile(r"`[a-zA-Z]+\([^`]*\)`")),
    ("superlative", re.compile(r"(최고|최상|최적|최강|완벽|유일|무조건|절대|완전히|가장\s)")),
]

findings = 0
files = sys.argv[1:]
if not files:
    print(__doc__)
    sys.exit(2)

for path in files:
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    text = "\n".join(lines)
    for sec in SECTIONS:
        if sec not in text:
            print(f"{path}: missing section {sec!r}")
            findings += 1
    for n, line in enumerate(lines, 1):
        if line.startswith("#") and not line.startswith("##"):
            continue  # 파일 제목 줄
        for kind, rx in CHECKS:
            for m in rx.finditer(line):
                print(f"{path}:{n}: {kind}: {m.group(0)!r}")
                findings += 1

print(f"checked {len(files)} files, {findings} findings")
sys.exit(0 if findings == 0 else 1)
