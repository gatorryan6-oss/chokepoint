"""regenerate.py - re-run every tool that writes a scorecard, in dependency order.

    .venv\\Scripts\\python.exe tools/regenerate.py            all of them
    .venv\\Scripts\\python.exe tools/regenerate.py m74_risk   just these

A tool starts as soon as every tool it reads from has finished, up to WORKERS
at once. If one fails, everything that reads from it is skipped and named,
because a scorecard built on a stale one is worse than none. Do not edit the
repository while it runs. Logs go to the folder named by CHOKEPOINT_LOGS, or
to a new temporary one. Exits non-zero unless every tool succeeded.
"""
import os
import subprocess
import sys
import tempfile
import time
from concurrent.futures import FIRST_COMPLETED, ThreadPoolExecutor, wait
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKERS = 6
# tool -> (extra arguments, the tools whose scorecards it reads)
JOBS = {
    "m48_rolling": ([], []),          # the longest, so it starts first
    "m56_leverage": (["--quiet"], []),
    "m32_seasons": ([], []),
    "m94_window": ([], []),
    "m40_fear": ([], ["m32_seasons"]),
    "m54_national": ([], []),
    "m36_foresight": ([], []),
    "snapshot": (["--fixture", "snapshots/current.json", "freeze",
                  "--force", "--label", "current"], []),
    "hormuz_2026": ([], []),
    "spr_2022": ([], []),
    "severity_sweep": ([], []),
    "m57_decompose": ([], []),
    "m64_clock": (["--quiet"], []),
    "m70_tranche_sensitivity": ([], []),
    "m67_duration": ([], ["m36_foresight"]),
    "m60_probe": ([], ["m40_fear"]),
    "m107_fear_why": ([], ["m40_fear"]),
    "m107_5_flat": ([], ["m107_fear_why"]),
    "m107_6_january": ([], ["m107_5_flat"]),
    "m108_split": ([], ["m107_6_january"]),
    "m61_locations": ([], ["m60_probe"]),
    "m74_risk": ([], ["m40_fear", "m60_probe"]),
    "m62_ownership": ([], ["m40_fear", "m60_probe", "m61_locations"]),
    "m85_probe": ([], ["m40_fear", "m62_ownership"]),
    "m87_probe": ([], ["m40_fear"]),
    "m87_why": ([], ["m87_probe"]),
    "m71_sweep": ([], ["snapshot", "m40_fear", "m67_duration",
                       "m62_ownership", "m56_leverage"]),
    "m76_sweep": (["--band", "data/m76_staging/switchable_band.json"],
                  ["m40_fear", "m62_ownership", "m56_leverage", "m74_risk",
                   "m70_tranche_sensitivity"]),
}


def run(name, logs):
    start = time.time()
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    if name != "snapshot":
        # one thread each, so the workers do not fight. The snapshot is
        # exempt: a tie-broken flow lands 4e-8 Mt away under one thread, and
        # its test compares to 1e-9 against an ordinary run (M93).
        env.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    with open(logs / f"{name}.log", "w", encoding="utf-8") as fh:
        code = subprocess.run(
            [sys.executable, str(ROOT / "tools" / f"{name}.py"), *JOBS[name][0]],
            cwd=ROOT, stdout=fh, stderr=subprocess.STDOUT,
            env=env).returncode
    return name, code, time.time() - start


def main(argv):
    unknown = [a for a in argv if a not in JOBS]
    if unknown:
        raise SystemExit(f"no such tool: {unknown}. Choose from {list(JOBS)}")
    todo = [n for n in JOBS if not argv or n in argv]
    logs = Path(os.environ.get("CHOKEPOINT_LOGS") or tempfile.mkdtemp())
    logs.mkdir(parents=True, exist_ok=True)
    print(f"{len(todo)} tools, {WORKERS} at a time, logs in {logs}", flush=True)
    waiting, done, bad, live = list(todo), set(), {}, set()
    with ThreadPoolExecutor(WORKERS) as pool:
        while waiting or live:
            for n in list(waiting):
                needs = [d for d in JOBS[n][1] if d in todo]
                broken = [d for d in needs if d in bad]
                if broken:
                    bad[n] = f"skipped, {broken[0]} failed"
                    waiting.remove(n)
                    print(f"XX {n}: {bad[n]}", flush=True)
                elif all(d in done for d in needs) and len(live) < WORKERS:
                    live.add(pool.submit(run, n, logs))
                    waiting.remove(n)
            if not live:
                continue
            finished, live = wait(live, return_when=FIRST_COMPLETED)
            for f in finished:
                name, code, secs = f.result()
                if code:
                    bad[name] = f"exit {code}, see {logs / (name + '.log')}"
                done.add(name)
                print(f"{'XX' if code else 'OK'} {name}: {secs:.0f} s"
                      f"{' ' + bad[name] if code else ''}", flush=True)
    print(f"finished: {len(todo) - len(bad)} of {len(todo)} succeeded")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
