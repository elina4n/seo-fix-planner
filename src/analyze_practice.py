"""
Συνοψίζει τα runs του practice από τα *_summary.csv του data/timings/.

    python src/analyze_practice.py
    python src/analyze_practice.py --dir data/timings

Βγάζει τέσσερις πίνακες σε μορφή Markdown:
  1. χρόνος κάθε διόρθωσης μόνης της (σειρά single), ανά γύρο
  2. παρενέργειες: ποιες άλλες διορθώσεις λύθηκαν χωρίς να τις δουλέψεις (επικάλυψη)
  3. ζευγάρια (σειρά pair): ο χρόνος της δεύτερης διόρθωσης σε σχέση με τον χρόνο της μόνης της
     στον γύρο --baseline (προεπιλογή r3), και αν η σειρά λύσης ταιριάζει με την ετικέτα
  4. διορθώσεις που χάλασαν ξανά

Προσοχή στην ερμηνεία: ο χρόνος της δεύτερης διόρθωσης σε ζευγάρι μπορεί να είναι
μικρότερος και λόγω μάθησης, όχι μόνο λόγω εξάρτησης. Δες τον μαζί με την πορεία των
γύρων (πίνακας 1) και με ζευγάρια και στις δύο σειρές.
"""
import argparse
import csv
import re
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=str(ROOT / "data" / "timings"))
    ap.add_argument("--baseline", default="r3",
                    help="ετικέτα του γύρου ατομικών runs για τη σύγκριση των ζευγών")
    args = ap.parse_args()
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

    print(f"\n## 3. Ζευγάρια: δεύτερη διόρθωση σε σχέση με τη μόνη της (βάση: γύρος {args.baseline})\n")
    base = {}
    for fix, items in per_fix.items():
        vals = [s for lbl, s in items if s is not None and lbl.lower() == args.baseline.lower()]
        if vals:
            base[fix] = statistics.median(vals)
    rows = []
    for sid, srows in sorted(pairs.items()):
        label = srows[0]["label"] or sid[:24]
        solved = sorted((r for r in srows if r["solved_rank"] != "" and r["role"] == "target"),
                        key=lambda r: int(r["solved_rank"]))
        if len(solved) < 2:
            rows.append((label, "δεν λύθηκαν και οι δύο", "", "", "", ""))
            continue
        first, second = solved[0], solved[1]
        m = re.match(r"p\d+_(F\d+)-(F\d+)$", srows[0]["label"] or "", re.I)
        if m:
            actual = (short(first["fix"]).upper(), short(second["fix"]).upper())
            order_ok = "ΟΚ" if actual == (m.group(1).upper(), m.group(2).upper()) else "ΛΑΘΟΣ ΣΕΙΡΑ"
        else:
            order_ok = "-"
        gap = num(second["net_duration_s"])
        alone = base.get(second["fix"])
        delta = "" if alone is None or gap is None else f"{(gap - alone):+.0f} s"
        rows.append((label, f"{short(first['fix'])} → {short(second['fix'])}", order_ok,
                     mmss(gap) if gap is not None else "",
                     mmss(alone) if alone is not None else "-", delta))
    print(table(["Run", "Σειρά λύσης", "Σειρά ετικέτας", "Χρόνος 2ης μετά την 1η",
                 f"2η μόνη της ({args.baseline})", "Διαφορά"], rows) if rows
          else "Δεν υπάρχουν pair runs.")
    print("\nΠροσοχή: ο χρόνος πέφτει με την εμπειρία. Η διαφορά αναφέρεται περιγραφικά (decisions.md, 19).")

    print("\n## 4. Διορθώσεις που χάλασαν ξανά\n")
    rows = []
    for sid, srows in sorted(sessions.items()):
        for r in srows:
            if int(r.get("times_broken") or 0) > 0:
                rows.append((sid[:30], short(r["fix"]), r["times_broken"]))
    print(table(["Run", "Διόρθωση", "Φορές"], rows) if rows else "Καμία.")


if __name__ == "__main__":
    main()
