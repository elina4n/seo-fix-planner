"""
Σειρά των ατομικών μετρήσεων του practice: κάθε γύρος έχει όλες τις in-scope
διορθώσεις, μία φορά η καθεμία, σε τυχαία σειρά. Κάθε run γίνεται με τον κλώνο
επαναφερμένο στην αρχική κατάσταση και στο timer: Σειρά = single, Στόχος = η διόρθωση,
Ετικέτα = r<γύρος>.

Το seed το διαλέγεις εσύ ΠΡΙΝ ξεκινήσεις και το γράφεις στο docs/log.md μαζί με το
αποτέλεσμα. Με το ίδιο seed και τον ίδιο κατάλογο βγαίνει πάντα η ίδια σειρά.

    python src/practice_schedule.py --seed 2612
    python src/practice_schedule.py --seed 2612 --repeats 4
"""
import argparse
import random
import sys
from pathlib import Path

import yaml

import checks

ROOT = Path(__file__).resolve().parents[1]
CONFIG_FILE = ROOT / "catalog" / "config.yaml"


def make_schedule(fix_ids, repeats, seed):
    rng = random.Random(seed)
    return [rng.sample(fix_ids, len(fix_ids)) for _ in range(repeats)]


def main():
    parser = argparse.ArgumentParser(description="Τυχαία σειρά ατομικών runs ανά γύρο.")
    parser.add_argument("--seed", type=int, required=True,
                        help="ακέραιος που διαλέγεις εσύ πριν ξεκινήσεις")
    parser.add_argument("--repeats", type=int,
                        help="πόσοι γύροι (προεπιλογή: practice.repeats από το config.yaml)")
    args = parser.parse_args()

    repeats = args.repeats
    if repeats is None:
        with open(CONFIG_FILE, encoding="utf-8") as f:
            repeats = (yaml.safe_load(f).get("practice") or {}).get("repeats")
    if not repeats:
        sys.exit("Δεν υπάρχει practice.repeats στο config.yaml, δώσε --repeats.")

    fix_ids = [f["id"] for f in checks.load_fixes()]
    schedule = make_schedule(fix_ids, repeats, args.seed)
    print(f"seed={args.seed} repeats={repeats} πεδίο={','.join(fix_ids)}\n")
    print("| Γύρος | " + " | ".join(f"{i}ο run" for i in range(1, len(fix_ids) + 1)) + " |")
    print("|---|" + "---|" * len(fix_ids))
    for r, order in enumerate(schedule, 1):
        print(f"| r{r} | " + " | ".join(i.split("_")[0] for i in order) + " |")


if __name__ == "__main__":
    main()
