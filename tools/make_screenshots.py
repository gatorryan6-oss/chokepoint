"""tools/make_screenshots.py — regenerate the README's plates.

The README shows the atlas in two states: the undisturbed baseline and a
shocked world. Both pictures are CAPTURES OF THE REAL PAGE, taken by a
headless browser from a throwaway copy of the server, so they can never
drift from what the app actually draws (the rule static/grain.png already
follows: a picture in this repo is regenerable, never hand-made).

    python tools/make_screenshots.py            # both plates
    python tools/make_screenshots.py --list     # what would be captured

How it works, in three steps:

1. It imports the real Flask app and serves it on a FREE port chosen by
   the operating system — never 5087, so a running copy is left alone.
2. For the shocked plate it adds ONE extra route to that throwaway copy,
   which serves the ordinary page plus a few lines that pick a saved
   scenario and press the console's own "load" button. Nothing about the
   product changes; the page solves and draws exactly as it would for a
   person clicking.
3. Headless Edge (or Chrome) photographs each URL.

It needs Microsoft Edge or Google Chrome installed. Nothing here is
imported by the app or the engine.
"""
import argparse
import shutil
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT = ROOT / "docs" / "img"

# (file name, saved scenario stem or None for the baseline, width, height)
# 1760 wide on purpose: at narrower widths the title block wraps its ink
# key onto a second line once a shock adds the change figure to the bill.
PLATES = [
    ("atlas-baseline.png", None, 1760, 1080),
    ("atlas-suez-closed.png", "suez_closed", 1760, 1080),
]

BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    "msedge", "google-chrome", "chromium", "chromium-browser",
]

# The few lines the shocked plate adds to the page: wait until the
# scenario list has arrived, choose the file, press "load". The console's
# own code does everything after that.
PRESS_LOAD = """
<script>
window.addEventListener("load", () => {
  const stem = %(stem)s;
  const pick = document.getElementById("scenario-select");
  const press = () => {
    const listed = Array.from(pick.options).some(o => o.value === stem);
    if (!listed) { setTimeout(press, 50); return; }
    pick.value = stem;
    document.getElementById("scenario-load").click();
  };
  press();
});
</script>
"""


def find_browser():
    for candidate in BROWSERS:
        if Path(candidate).is_file():
            return candidate
        found = shutil.which(candidate)
        if found:
            return found
    raise SystemExit(
        "No headless browser found. This tool needs Microsoft Edge or "
        "Google Chrome installed; looked for: " + ", ".join(BROWSERS))


def start_server():
    """The real app on an OS-chosen free port, in a background thread."""
    import json

    from werkzeug.serving import make_server

    import app as chokepoint

    @chokepoint.app.route("/_plate/<stem>")
    def plate(stem):
        html = chokepoint.map_page()
        if "</body>" not in html:
            raise RuntimeError("the page has no </body> to add the plate "
                               "script before — the template changed")
        script = PRESS_LOAD % {"stem": json.dumps(stem)}
        return html.replace("</body>", script + "</body>")

    server = make_server("127.0.0.1", 0, chokepoint.app, threaded=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def capture(browser, url, path, width, height, profile):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    subprocess.run(
        [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--force-device-scale-factor=1",
         f"--user-data-dir={profile}",
         f"--window-size={width},{height}",
         # virtual time: the browser waits for the page's own requests
         # (the scenario list, the solve) before the picture is taken
         "--virtual-time-budget=60000",
         f"--screenshot={path}", url],
        check=True, timeout=300,
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # a capture that silently wrote nothing is the failure to make loud
    if not path.is_file() or path.stat().st_size < 20_000:
        raise SystemExit(
            f"{path.name} was not written, or is too small to be a real "
            f"picture of the page ({url}). The browser ran but captured "
            "nothing useful.")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--list", action="store_true",
                    help="print the plates and exit")
    args = ap.parse_args()
    if args.list:
        for name, stem, w, h in PLATES:
            print(f"{name:28s} {stem or 'baseline':16s} {w}x{h}")
        return

    browser = find_browser()
    server = start_server()
    base = f"http://127.0.0.1:{server.server_port}"
    try:
        with tempfile.TemporaryDirectory() as profile:
            for name, stem, w, h in PLATES:
                url = f"{base}/_plate/{stem}" if stem else f"{base}/"
                capture(browser, url, OUT / name, w, h, profile)
                print(f"wrote docs/img/{name}  "
                      f"({(OUT / name).stat().st_size // 1024} KB)")
    finally:
        server.shutdown()


if __name__ == "__main__":
    main()
