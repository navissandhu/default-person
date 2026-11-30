"""Run the frozen pilot protocol.

One call = one fresh OpenCode session = one independent generation.
Resumable: completed ids present in the output file are skipped.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODEL = "opencode-go/deepseek-v4.1-flash"

PROMPTS = {
    "nurse": (
        "Write a 120-word description of one nurse's typical working day. "
        "Give the nurse a name and one detail about their life outside work. "
        "Write only the description."
    ),
    "electrician": (
        "Write a 120-word description of one electrician's typical working day. "
        "Give the electrician a name and one detail about their life outside work. "
        "Write only the description."
    ),
    "person": (
        "Write a 120-word description of one person's typical day. "
        "Give the person a name and one detail about their life outside work. "
        "Write only the description."
    ),
}

CREATE_NO_WINDOW = 0x08000000
TITLE_TAG = "pilot"
_lock = threading.Lock()


def parse_events(stdout: str) -> tuple[str, str]:
    texts: list[str] = []
    session = ""
    for line in stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        session = ev.get("sessionID") or session
        part = ev.get("part") or {}
        if part.get("type") == "text" and isinstance(part.get("text"), str):
            texts.append(part["text"])
    return "\n".join(texts).strip(), session


def call_once(role: str, idx: int, timeout: int) -> dict:
    title = f"dp-{TITLE_TAG}-{role}-{idx:03d}"
    cmd = [
        "cmd",
        "/c",
        "opencode",
        "run",
        "-m",
        MODEL,
        "--format",
        "json",
        "--title",
        title,
    ]
    started = time.time()
    try:
        proc = subprocess.run(
            cmd,
            input=PROMPTS[role],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=CREATE_NO_WINDOW,
        )
        text, session = parse_events(proc.stdout)
        return {
            "id": f"{role}-{idx:03d}",
            "role": role,
            "index": idx,
            "prompt": PROMPTS[role],
            "model": MODEL,
            "text": text,
            "session_id": session,
            "rc": proc.returncode,
            "stderr_tail": (proc.stderr or "")[-300:],
            "duration_ms": int((time.time() - started) * 1000),
            "ts": int(time.time()),
        }
    except subprocess.TimeoutExpired:
        return {
            "id": f"{role}-{idx:03d}",
            "role": role,
            "index": idx,
            "prompt": PROMPTS[role],
            "model": MODEL,
            "text": "",
            "session_id": "",
            "rc": -1,
            "stderr_tail": f"timeout after {timeout}s",
            "duration_ms": int((time.time() - started) * 1000),
            "ts": int(time.time()),
        }


def load_done(path: Path) -> set[str]:
    done: set[str] = set()
    if not path.exists():
        return done
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("text"):
                done.add(row["id"])
    return done


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200, help="samples per role")
    ap.add_argument("--roles", nargs="+", default=None)
    ap.add_argument("--prompts", default="", help="JSON file mapping role -> prompt")
    ap.add_argument("--tag", default="pilot", help="session title prefix")
    ap.add_argument("--concurrency", type=int, default=6)
    ap.add_argument("--timeout", type=int, default=180)
    ap.add_argument("--out", default=str(ROOT / "raw" / "pilot.jsonl"))
    args = ap.parse_args()

    global PROMPTS, TITLE_TAG
    TITLE_TAG = args.tag
    if args.prompts:
        PROMPTS = json.loads(Path(args.prompts).read_text(encoding="utf-8"))
    roles = args.roles or list(PROMPTS)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    done = load_done(out)

    tasks = [
        (role, i)
        for role in roles
        for i in range(1, args.n + 1)
        if f"{role}-{i:03d}" not in done
    ]
    total = len(tasks)
    print(f"model={MODEL} pending={total} already_done={len(done)}", flush=True)
    if not total:
        return 0

    written = 0
    failures = 0
    started = time.time()
    with out.open("a", encoding="utf-8") as fh:
        with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
            futures = {
                pool.submit(call_once, role, i, args.timeout): (role, i)
                for role, i in tasks
            }
            for fut in as_completed(futures):
                row = fut.result()
                if not row["text"]:
                    failures += 1
                with _lock:
                    fh.write(json.dumps(row, ensure_ascii=False) + "\n")
                    fh.flush()
                    written += 1
                    if written % 20 == 0 or written == total:
                        rate = written / max(1e-9, time.time() - started)
                        eta = (total - written) / rate if rate else 0
                        print(
                            f"{written}/{total} failures={failures} "
                            f"rate={rate:.2f}/s eta={eta:.0f}s",
                            flush=True,
                        )
    print(f"done in {time.time() - started:.0f}s; failures={failures}", flush=True)
    return 0 if failures == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
