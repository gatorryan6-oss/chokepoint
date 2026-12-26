"""run_suite.py - the whole test suite, in parallel parts, counted by script.

    .venv\\Scripts\\python.exe tools/run_suite.py            run everything
    .venv\\Scripts\\python.exe tools/run_suite.py --parts 4  use fewer parts
    .venv\\Scripts\\python.exe tools/run_suite.py --list     only count the tests

WHY THIS EXISTS. The serial suite takes about twenty-five minutes, which
outlives the ten-minute cap on a foreground command, and its result was
miscounted by eye twice at M77. This splits the suite into independent
parts, runs them side by side, and adds the totals up from pytest's own
result files. First used from a scratch folder at M83; made permanent at M84.

HOW IT SPLITS. Every `test_*` function at the top level of a test file is
one unit. The two big files are dealt out round-robin so each part gets a
mix of slow and fast tests. A file that defines tests any other way (in a
class, by parametrising at module level) is run WHOLE, so nothing can be
left out by the split - and the script proves that: it asks pytest how many
tests exist, and refuses to report a result if the parts ran a different
number.

DO NOT EDIT THE TREE WHILE THIS RUNS. The parts read the same files.
"""

import argparse
import ast
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TESTS = ROOT / "tests"
COUNTS = ("tests", "failures", "errors", "skipped")


def _units(path):
    """The top-level test functions of a file as pytest ids, or the file
    itself when it holds tests this simple reading could miss."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    rel = f"tests/{path.name}"
    if any(isinstance(n, ast.ClassDef) and n.name.startswith("Test")
           for n in tree.body):
        return [rel]
    return [f"{rel}::{n.name}" for n in tree.body
            if isinstance(n, ast.FunctionDef) and n.name.startswith("test_")]


def plan(parts):
    """Deal every unit out across `parts` lists, biggest files first."""
    files = sorted(TESTS.glob("test_*.py"),
                   key=lambda p: -p.stat().st_size)
    shards = [[] for _ in range(parts)]
    i = 0
    for f in files:
        for unit in _units(f):
            shards[i % parts].append(unit)
            i += 1
    return [s for s in shards if s]


def collected():
    """How many tests pytest itself says exist - the number the parts must
    add up to. Read from pytest's own summary line."""
    r = subprocess.run([sys.executable, "-m", "pytest", "--collect-only",
                        "-q", "-p", "no:cacheprovider", "tests"],
                       cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    text = r.stdout + r.stderr
    m = re.search(r"(\d+) tests? collected", text)
    if m:
        return int(m.group(1))
    # Quiet mode on the pytest installed here prints "tests/file.py: N" per
    # file and no summary line, so add those up.
    per_file = re.findall(r"^tests[\\/]\S+\.py: (\d+)\s*$", text, re.M)
    if not per_file:
        raise SystemExit("could not read pytest's collection count:\n"
                         + text[-800:])
    return sum(int(n) for n in per_file)


def run_part(k, units, out):
    t = time.time()
    r = subprocess.run([sys.executable, "-m", "pytest", "-q",
                        "-p", "no:cacheprovider", "-rfEs",
                        f"--junitxml={out / f'{k}.xml'}",
                        # pytest.ini points every run at one temp folder and
                        # clears it at start, so parallel parts would delete
                        # each other's files. One folder per part.
                        f"--basetemp={ROOT / '.pytest_tmp' / f'part_{k}'}",
                        *units],
                       cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    (out / f"{k}.txt").write_text(r.stdout + r.stderr, encoding="utf-8")
    return k, r.returncode, round(time.time() - t)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--parts", type=int, default=8)
    ap.add_argument("--out", type=Path, default=None,
                    help="where the per-part results go (default: a new "
                         "temporary folder, printed)")
    ap.add_argument("--list", action="store_true",
                    help="count the tests and show the split; run nothing")
    a = ap.parse_args()
    if a.parts < 1:
        raise SystemExit("--parts must be at least 1")

    shards = plan(a.parts)
    expected = collected()
    if a.list:
        for k, s in enumerate(shards):
            print(f"part {k}: {len(s)} units")
        print(f"pytest collects {expected} tests")
        return 0

    out = a.out or Path(tempfile.mkdtemp(prefix="chokepoint_suite_"))
    out.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with ThreadPoolExecutor(len(shards)) as ex:
        res = list(ex.map(lambda ks: run_part(ks[0], ks[1], out),
                          enumerate(shards)))

    tot = dict.fromkeys(COUNTS, 0)
    for k, _, _ in res:
        xml = out / f"{k}.xml"
        if not xml.exists():
            raise SystemExit(f"part {k} wrote no result file - it crashed "
                             f"before pytest could report. Read {out / f'{k}.txt'}")
        x = xml.read_text(encoding="utf-8")
        for c in COUNTS:
            tot[c] += int(re.search(rf'<testsuite [^>]*{c}="(\d+)"', x)[1])

    passed = tot["tests"] - tot["failures"] - tot["errors"] - tot["skipped"]
    for k, rc, secs in res:
        print(f"part {k}: exit {rc}, {secs}s")
    for k, _, _ in res:
        for line in (out / f"{k}.txt").read_text(encoding="utf-8").splitlines():
            if line.startswith(("FAILED", "ERROR")):
                print(line[:200])
    print(f"results in {out}")
    if tot["tests"] != expected:
        raise SystemExit(f"THE SPLIT LOST TESTS: the parts ran {tot['tests']} "
                         f"but pytest collects {expected}. This result "
                         "cannot be trusted; fix the split before quoting it.")
    print(f"SUITE: {passed} passed, {tot['failures']} failed, "
          f"{tot['errors']} errors, {tot['skipped']} skipped "
          f"({tot['tests']} tests, {round(time.time() - t0)}s)")
    return 1 if tot["failures"] or tot["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
