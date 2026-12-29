"""
Συνοψίζει τα runs του practice από τα *_summary.csv του data/timings/.

    python src/analyze_practice.py
    python src/analyze_practice.py --dir data/timings

Βγάζει πέντε πίνακες σε μορφή Markdown:
  1. χρόνος κάθε διόρθωσης μόνης της (σειρά single), ανά γύρο
  2. παρενέργειες: ποιες άλλες διορθώσεις λύθηκαν χωρίς να τις δουλέψεις (επικάλυψη)
  3. ζευγάρια (σειρά pair), περιγραφικά: ο χρόνος της δεύτερης διόρθωσης σε σχέση με τη
     βάση της (γεωμετρικός μέσος των γύρων baseline_rounds του config.yaml), και αν η σειρά
     λύσης ταιριάζει με την ετικέτα
  4. κανόνας δήλωσης σχέσης (docs/decisions.md, 24): όριο threshold_k·s και κεντράρισμα
     ανά στόχο, μόνο για runs με σωστή σειρά
  5. διορθώσεις που χάλασαν ξανά

Ο χρόνος πέφτει με την εμπειρία: η διαφορά δεν σημαίνει από μόνη της σχέση.
Το «δεν ανιχνεύτηκε» δεν σημαίνει «δεν υπάρχει».
"""
import argparse
import csv
import math
import re
import statistics
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG_FILE = ROOT / "catalog" / "config.yaml"
LABEL_RE = re.compile(r"p(\d+)_(F\d+)-(F\d+)$", re.I)


def mmss(seconds):
    seconds = int(round(seconds))
    return f"{seconds // 60}:{seconds % 60:02d}"


def num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def load_sessions(directory):
    sessions = defaultdict(list)
    for path in sorted(Path(directory).glob("*_summary.csv")):
        with open(path, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                sessions[row["session"]].append(row)
    return sessions


def short(fix):
    return fix.split("_")[0]


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def pct(d):
    """log-διαφορά -> ποσοστό, με πρόσημο"""
    return f"{(math.exp(d) - 1) * 100:+.0f}%"


def load_practice_config():
    cfg = {}
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, encoding="utf-8") as f:
            cfg = (yaml.safe_load(f) or {}).get("practice") or {}
    return cfg


def main():
    cfg = load_practice_config()
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(ROOT / "data" / "timings"))
    ap.add_argument("--baseline", nargs="+", default=cfg.get("baseline_rounds", ["r2", "r3"]),
                    help="ετικέτες των γύρων ατομικών runs που φτιάχνουν τη βάση")
    ap.add_argument("--k", type=float, default=cfg.get("threshold_k", 2.5),
                    help="πολλαπλασιαστής του θορύβου s για το όριο (decisions.md, 24)")
    args = ap.parse_args()
    baseline_rounds = [b.lower() for b in args.baseline]
    sessions = load_sessions(args.dir)
    if not sessions:
        print("Δεν βρέθηκαν *_summary.csv στο", args.dir)
        return

    singles = {sid: rows for sid, rows in sessions.items() if rows[0]["order"] == "single"}
    pairs = {sid: rows for sid, rows in sessions.items() if rows[0]["order"] == "pair"}

    # 1. χρόνοι ανά διόρθωση μόνης της
    per_fix = defaultdict(list)       # fix -> [(label, seconds)]
    side = defaultdict(lambda: defaultdict(int))
    runs_of = defaultdict(int)
    for sid, rows in sorted(singles.items()):
        target_rows = [r for r in rows if r["role"] == "target"]
        if len(target_rows) != 1:
            continue
        t = target_rows[0]
        fix = t["fix"]
        runs_of[fix] += 1
        secs = num(t["net_from_start_s"])
        per_fix[fix].append((t["label"] or sid[:15], secs))
        for r in rows:
            if r["role"] == "observed" and r["solved_rank"] != "":
                side[fix][r["fix"]] += 1

    print("## 1. Χρόνος διόρθωσης μόνης της (καθαρός χρόνος από το Start)\n")
    rows = []
    for fix in sorted(per_fix):
        vals = [s for _, s in per_fix[fix] if s is not None]
        runs = ", ".join(f"{lbl}: {mmss(s) if s is not None else 'δεν λύθηκε'}"
                         for lbl, s in per_fix[fix])
        rows.append((short(fix), len(per_fix[fix]), runs,
                     mmss(statistics.median(vals)) if vals else "-"))
    print(table(["Διόρθωση", "Runs", "Ανά run", "Διάμεσος"], rows))

    print("\n## 2. Παρενέργειες: λύθηκαν χωρίς να δουλευτούν\n")
    rows = []
    for fix in sorted(side):
        for other, n in sorted(side[fix].items()):
            rows.append((short(fix), short(other), f"{n} από {runs_of[fix]}"))
    print(table(["Δουλεύτηκε", "Λύθηκε επίσης", "Runs"], rows) if rows
          else "Καμία παρενέργεια στα single runs.")

    # βάση ανά διόρθωση και θόρυβος s από τα ατομικά runs
    base = {}
    log_vars = []
    for fix, items in per_fix.items():
        vals = [(lbl.lower(), s) for lbl, s in items if s is not None and s > 0]
        wanted = [s for lbl, s in vals if lbl in baseline_rounds]
        if len(wanted) == len(baseline_rounds):
            base[fix] = math.exp(statistics.mean(math.log(s) for s in wanted))
        if len(vals) >= 2:
            log_vars.append(statistics.variance([math.log(s) for _, s in vals]))
    s_pool = math.sqrt(statistics.mean(log_vars)) if log_vars else None

    print(f"\n## 3. Ζευγάρια, περιγραφικά (βάση: γεωμετρικός μέσος {', '.join(baseline_rounds)})\n")
    obs = []   # (rep, first, second, d, event, valid)
    rows = []
    for sid, srows in sorted(pairs.items()):
        label = srows[0]["label"] or sid[:24]
        solved = sorted((r for r in srows if r["solved_rank"] != "" and r["role"] == "target"),
                        key=lambda r: int(r["solved_rank"]))
        event = any(int(r.get("times_broken") or 0) > 0 for r in srows) or \
            any(r["role"] == "observed" and r["solved_rank"] != "" for r in srows)
        if len(solved) < 2:
            rows.append((label, "δεν λύθηκαν και οι δύο", "", "", "", ""))
            continue
        first, second = solved[0], solved[1]
        m = LABEL_RE.match(srows[0]["label"] or "")
        actual = (short(first["fix"]).upper(), short(second["fix"]).upper())
        if m:
            order_ok = "ΟΚ" if actual == (m.group(2).upper(), m.group(3).upper()) else "ΛΑΘΟΣ ΣΕΙΡΑ"
        else:
            order_ok = "-"
        gap = num(second["net_duration_s"])
        alone = base.get(second["fix"])
        delta = ""
        if alone is not None and gap is not None:
            delta = f"{(gap - alone):+.0f} s ({pct(math.log(gap / alone))})" if gap > 0 else ""
        rows.append((label, f"{short(first['fix'])} → {short(second['fix'])}", order_ok,
                     mmss(gap) if gap is not None else "",
                     mmss(alone) if alone is not None else "-", delta))
        if m and order_ok == "ΟΚ" and gap and gap > 0 and alone:
            obs.append((int(m.group(1)), actual[0], actual[1], math.log(gap / alone), event))
    print(table(["Run", "Σειρά λύσης", "Σειρά ετικέτας", "Χρόνος 2ης μετά την 1η",
                 "2η μόνη της (βάση)", "Διαφορά"], rows) if rows else "Δεν υπάρχουν pair runs.")

    print(f"\n## 4. Κανόνας δήλωσης σχέσης (decisions.md, 24), k = {args.k:g}\n")
    if s_pool is None or not obs:
        print("Δεν αρκούν δεδομένα: χρειάζονται ατομικά runs (≥2 ανά διόρθωση) και pair runs με σωστή σειρά.")
    else:
        limit = args.k * s_pool
        print(f"Θόρυβος ατομικών runs s ≈ {s_pool * 100:.1f}% (κοινή τυπική απόκλιση των log χρόνων). "
              f"Όριο k·s ≈ ±{(math.exp(limit) - 1) * 100:.0f}%.\n")
        by_pair = defaultdict(dict)       # (a,b) -> rep -> (d, event)
        for rep, a, b, d, ev in obs:
            by_pair[(a, b)][rep] = (d, ev)
        offset = {}
        for tgt in sorted({b for _, b in by_pair}):
            firsts = [by_pair[(a, b)][1][0] for (a, b) in by_pair if b == tgt and 1 in by_pair[(a, b)]]
            offset[tgt] = statistics.median(firsts) if len(firsts) >= 3 else None
        rows = []
        for (a, b), reps in sorted(by_pair.items()):
            off = offset.get(b)
            if off is None:
                rows.append((f"{a} → {b}", "-", "-", "λείπει η 1η επανάληψη σε ζεύγη του στόχου (<3)"))
                continue
            cells, dcs, events = [], [], []
            for rep in sorted(reps):
                d, ev = reps[rep]
                dc = d - off
                dcs.append(dc)
                events.append(ev)
                cells.append(f"r{rep}: {pct(d)} → {pct(dc)}" + (" ⚑" if ev else ""))
            first_over = abs(dcs[0]) > limit
            if len(dcs) >= 2:
                same = all(x > 0 for x in dcs) or all(x < 0 for x in dcs)
                over = all(abs(x) > limit for x in dcs)
                if same and over:
                    verdict = "ΣΧΕΣΗ: " + ("ταχύτερη" if dcs[0] < 0 else "βραδύτερη") + " η 2η"
                elif all(events):
                    verdict = "ΓΕΓΟΝΟΣ και στις 2 επαναλήψεις (broken_again ή παρενέργεια), περιγραφικά"
                else:
                    verdict = "δεν δηλώνεται"
            elif first_over or events[0]:
                verdict = "ΥΠΟΨΗΦΙΟ: κάνε 2η επανάληψη" + (" (γεγονός ⚑)" if events[0] else "")
            else:
                verdict = "δεν ανιχνεύτηκε"
            rows.append((f"{a} → {b}", pct(off), "; ".join(cells), verdict))
        print(table(["Ζεύγος (1η → 2η)", "Κεντράρισμα (μάθηση)", "Διαφορά από βάση → μετά κεντράρισμα", "Απόφαση"], rows))
        print("\n⚑ = γεγονός στο run (διόρθωση που χάλασε ξανά ή λύθηκε άλλη χωρίς να δουλευτεί).")
        print("Το «δεν ανιχνεύτηκε» δεν σημαίνει «δεν υπάρχει» (η ισχύς είναι χαμηλή αν ο θόρυβος είναι ≥20%).")

    print("\n## 5. Διορθώσεις που χάλασαν ξανά\n")
    rows = []
    for sid, srows in sorted(sessions.items()):
        for r in srows:
            if int(r.get("times_broken") or 0) > 0:
                rows.append((sid[:30], short(r["fix"]), r["times_broken"]))
    print(table(["Run", "Διόρθωση", "Φορές"], rows) if rows else "Καμία.")


if __name__ == "__main__":
    main()
