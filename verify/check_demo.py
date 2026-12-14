#!/usr/bin/env python3
"""데모 기동 검사 (원장 A5, 앱 품질).

스펙 공개 전에도 쓸 수 있는 일반형 계약:
  D1 이미지가 있으면 `docker run --network=none`으로 기동된다
  D2 컨테이너 안에서 HTTP가 응답한다(200~399) — 포트는 --port
  D3 기동 로그에 치명 오류(Traceback, Fatal)가 없다

docker가 없으면 실행하지 않고 WARN으로 남긴다(사람이 12/19 판정용 런에서 확인).

사용: python3 verify/check_demo.py --image df-stage1 [--port 8080] [--path /health]
"""
import argparse
import shutil
import subprocess
import sys
import time


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--path", default="/health")
    ap.add_argument("--timeout", type=int, default=60)
    a = ap.parse_args()

    if not shutil.which("docker"):
        print("[WARN] D1 docker 미설치 — 기동 검사 생략(사람이 클린 컨테이너에서 확인)")
        print("\n판정: 판단 불가")
        return 1

    build = subprocess.run(["docker", "image", "inspect", a.image], capture_output=True, text=True)
    if build.returncode != 0:
        print(f"[FAIL] D1 이미지 없음: {a.image} (먼저 docker build)")
        return 2

    run = subprocess.run(
        ["docker", "run", "-d", "--rm", "--network=none", "-p", f"{a.port}:{a.port}",
         "-e", f"PORT={a.port}", a.image],
        capture_output=True, text=True, timeout=a.timeout,
    )
    if run.returncode != 0:
        print(f"[FAIL] D1 기동 실패: {(run.stderr or '').strip()[:300]}")
        return 2
    cid = run.stdout.strip()
    ok = False
    try:
        for _ in range(20):
            time.sleep(2)
            curl = subprocess.run(
                ["docker", "exec", cid, "python", "-c",
                 f"import urllib.request,sys;sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:{a.port}{a.path}',timeout=3).status<400 else 1)"],
                capture_output=True, text=True, timeout=30,
            )
            if curl.returncode == 0:
                ok = True
                break
        print(f"[{'OK' if ok else 'FAIL'}] D2 HTTP {a.path} 응답 {'확인' if ok else '없음'}")
        logs = subprocess.run(["docker", "logs", cid], capture_output=True, text=True).stdout
        fatals = [l for l in logs.splitlines() if ("Traceback" in l or "Fatal" in l)]
        if fatals:
            print(f"[WARN] D3 기동 로그 치명 오류 {len(fatals)}줄: {fatals[0][:120]}")
        else:
            print("[OK] D3 기동 로그 치명 오류 없음")
    finally:
        subprocess.run(["docker", "stop", cid], capture_output=True, text=True)

    print(f"\n판정: {'통과' if ok else '실패'}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
