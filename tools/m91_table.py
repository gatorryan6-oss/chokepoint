"""M91: the growers compared, from the staged hunt. Wired into nothing.

Reads data/m91_staging/{stocks,calendars}.json and the carried production in
data/world.json, prints one table, and writes data/m91_staging/growers.json.

THE SIZE CHECK, and why it is here. A harvest that arrives in three months
and is used over twelve must sit somewhere in between. `needed` is that pile,
computed from the carried annual crop and the harvest months: the gap between
the fullest and emptiest month if the crop leaves the country at an even
rate. `seen` is the same gap in the published stock series, inside one twelve-month
stretch. A grower whose
published silo is much smaller than the pile its harvest needs has stock
nobody counted (on farms, in private hands); giving it a season would leave
the model nowhere to put the crop.

The even rate is an ASSUMPTION, and so are the month weights below (even
inside a sourced window; AMIS peak months count double). They are a screen
for M92, not a profile for the dataset.

Run:  .venv/Scripts/python.exe tools/m91_table.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGE = ROOT / "data" / "m91_staging"

# crop -> {month: weight}; the windows are the ones cited in calendars.json.
WINDOWS = {
    "canada": {"wheat": {8: 1, 9: 1, 10: 1}, "corn": {10: 1, 11: 1}},
    "south_africa": {"corn": "deliveries"},
    "russia": {"wheat": {7: 1, 8: 1, 9: 1}, "corn": {9: 1, 10: 1, 11: 1}},
    "ukraine": {"wheat": {7: 2, 8: 1}, "corn": {9: 1, 10: 1, 11: 1}},
    "argentina": {"wheat": {11: 1, 12: 1, 1: 1},
                  "corn": {4: 1, 5: 1, 6: 1, 7: 1, 8: 1}},
    "caspian": {"wheat": {8: 1, 9: 1, 10: 1}},
    "india": {"wheat": {3: 1, 4: 1, 5: 1}},
    "brazil": {"corn": {3: .105, 4: .105, 6: .79 / 7, 7: 1.58 / 7,
                        8: 1.58 / 7, 9: .79 / 7, 10: .79 / 7}},
}
# Carried annual crops, Mt, split as the dataset's own notes split them.
CROPS = {
    "canada": {"wheat": 35.0, "corn": 16.5}, "south_africa": {"corn": 16.5},
    "russia": {"wheat": 88.5, "corn": 17.2},
    "ukraine": {"wheat": 25.4, "corn": 31.8},
    "argentina": {"wheat": 21.0, "corn": 55.0}, "caspian": {"wheat": 16.0},
    "india": {"wheat": 121.0}, "brazil": {"corn": 139.0},
}


def pile_needed(crops, windows):
    """Fullest minus emptiest month, if the crop leaves at an even rate."""
    arrive = [0.0] * 12
    for crop, tonnes in crops.items():
        weights = windows[crop]
        total = sum(weights.values())
        for month, weight in weights.items():
            arrive[month - 1] += tonnes * weight / total
    level, path = 0.0, []
    for month in range(12):
        level += arrive[month] - sum(crops.values()) / 12
        path.append(level)
    return max(path) - min(path)


def pile_seen(path):
    """The largest rise-or-fall inside any one twelve-month stretch.

    Taking max minus min over the whole series would set one year's low
    against another year's bigger crop.
    """
    def index(month):
        year, number = month.split("-")
        return int(year) * 12 + int(number)
    best = 0.0
    for start in path:
        window = [v for m, v in path.items()
                  if 0 <= index(m) - index(start) < 12]
        best = max(best, max(window) - min(window))
    return best


def combined(record, crops):
    """The months in which EVERY carried crop has a reading, summed."""
    series = [record[c] for c in crops if c in record]
    if len(series) != len(crops):
        raise SystemExit(f"no series for one of {list(crops)}")
    shared = set.intersection(*(set(s) for s in series))
    return {m: round(sum(s[m] for s in series), 4) for m in sorted(shared)}


def main():
    stocks = json.loads((STAGE / "stocks.json").read_text("utf-8"))
    calendar = json.loads((STAGE / "calendars.json").read_text("utf-8"))
    world = json.loads((ROOT / "snapshots" / "pre_m93" / "world.json").read_text("utf-8"))
    carried = {n["id"]: n["production"].get("grain", {}).get("value", 0.0)
               for n in world["nodes"]}
    rows = {}
    for node, crops in CROPS.items():
        # India's corn has no stock series; every other split must be whole.
        if node != "india" and abs(sum(crops.values()) - carried[node]) > 1e-6:
            raise SystemExit(f"{node}: crop split {sum(crops.values())} is not "
                             f"the carried {carried[node]}")
        windows = dict(WINDOWS[node])
        if windows.get("corn") == "deliveries":
            months = calendar["growers"][node]["corn"]["deliveries_mt"]
            windows["corn"] = {int(m): v for m, v in months.items()}
        record = stocks["growers"][node]
        path = combined(record, crops)
        if node == "russia":  # farms alone cannot stand for the country
            extra = record["processors_all_grain"]
            path = {m: round(v + extra[m], 3) for m, v in path.items()
                    if m in extra}
        needed = pile_needed(crops, windows)
        seen = pile_seen(path)
        rows[node] = {
            "production_mt": carried[node], "readings": len(path),
            "january_opening_mt": path.get("2025-12"),
            "peak_mt": max(path.values()), "peak_month": max(path, key=path.get),
            "trough_mt": min(path.values()),
            "trough_month": min(path, key=path.get),
            "pile_needed_mt": round(needed, 1), "pile_seen_mt": round(seen, 1),
            "seen_over_needed": round(seen / needed, 2),
            "all_holders_counted": record["complete"], "scope": record["scope"]}
    order = sorted(rows, key=lambda n: -rows[n]["seen_over_needed"])
    print(f"{'grower':13}{'crop':>7}{'reads':>6}{'1 Jan':>7}{'peak':>7}"
          f"{'low':>6}{'needed':>8}{'seen':>7}{'share':>7}  all holders?")
    for n in order:
        r = rows[n]
        jan = "-" if r["january_opening_mt"] is None \
            else f"{r['january_opening_mt']:.1f}"
        print(f"{n:13}{r['production_mt']:7.1f}{r['readings']:6}{jan:>7}"
              f"{r['peak_mt']:7.1f}{r['trough_mt']:6.1f}"
              f"{r['pile_needed_mt']:8.1f}{r['pile_seen_mt']:7.1f}"
              f"{r['seen_over_needed']:7.0%}  {r['all_holders_counted']}")
    out = {"what": "Growers compared at M91; see tools/m91_table.py for the "
                   "two assumptions behind pile_needed.",
           "russia_note": "Farm wheat and corn plus ALL grain at processors, "
                          "so barley there inflates the level.",
           "rows": {n: rows[n] for n in order},
           "stay_flat": stocks["not_found"]}
    (STAGE / "growers.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False) + "\n", "utf-8")


if __name__ == "__main__":
    main()
