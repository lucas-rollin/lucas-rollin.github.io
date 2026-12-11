#!/usr/bin/env python3
"""Run the full local development server with CSS, JS, data, and Zola hot reload."""

from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NODE_BIN = ROOT / "node_modules" / ".bin"


def ensure_node_bins() -> tuple[str, str]:
    """Return local tailwindcss and esbuild binary paths or exit with guidance."""
    tailwind = NODE_BIN / "tailwindcss"
    esbuild = NODE_BIN / "esbuild"
    missing = [p.name for p in (tailwind, esbuild) if not p.exists()]
    if missing:
        print(f"Missing Node binaries ({', '.join(missing)}). Run 'npm install' first.", file=sys.stderr)
        raise SystemExit(1)
    return str(tailwind), str(esbuild)


def terminate_all(procs: list[tuple[str, subprocess.Popen[bytes]]]) -> None:
    """Terminate all spawned watcher process groups cleanly."""
    for _, proc in procs:
        if proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGTERM)
            except ProcessLookupError:
                pass

    deadline = time.monotonic() + 3.0
    for _, proc in procs:
        if proc.poll() is not None:
            continue
        remaining = max(0.0, deadline - time.monotonic())
        try:
            proc.wait(timeout=remaining)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass


def main(argv: list[str] | None = None) -> int:
    extra_zola_args = sys.argv[1:] if argv is None else argv
    tailwind_bin, esbuild_bin = ensure_node_bins()

    # Ensure generated JSON and public PDFs exist before Zola builds the site.
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_portfolio_data.py")], cwd=ROOT, check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "cv.py"), "public"], cwd=ROOT, check=True)

    commands: list[tuple[str, list[str]]] = [
        (
            "watch:css",
            # --poll avoids inotify exhaustion/deadlocks with zola serve; always/forever ignore closed stdin.
            [tailwind_bin, "-i", "./static/css/input.css", "-o", "./static/css/output.css", "--watch=always", "--poll"],
        ),
        (
            "watch:js",
            [esbuild_bin, "./static/js/entry.js", "--bundle", "--outfile=static/js/data.min.js", "--watch=forever"],
        ),
        (
            "watch:data",
            [sys.executable, str(ROOT / "scripts" / "build_portfolio_data.py"), "--watch"],
        ),
        (
            "zola",
            ["zola", "serve", "--extra-watch-path", "data/generated", *extra_zola_args],
        ),
    ]

    procs: list[tuple[str, subprocess.Popen[bytes]]] = []

    def handle_signal(_signum: int, _frame: object) -> None:
        raise KeyboardInterrupt

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    try:
        for name, cmd in commands:
            proc = subprocess.Popen(cmd, cwd=ROOT, start_new_session=True)
            procs.append((name, proc))

        while True:
            for name, proc in procs:
                code = proc.poll()
                if code is not None:
                    print(f"[dev] Process '{name}' exited with code {code}. Stopping watchers.", file=sys.stderr)
                    return code
            time.sleep(0.3)
    except KeyboardInterrupt:
        return 0
    finally:
        terminate_all(procs)


if __name__ == "__main__":
    raise SystemExit(main())
