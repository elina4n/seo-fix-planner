"""
Σειρά των ατομικών μετρήσεων του practice: κάθε γύρος έχει όλες τις in-scope
διορθώσεις, μία φορά η καθεμία, σε τυχαία σειρά. Κάθε run γίνεται με τον κλώνο
επαναφερμένο στην αρχική κατάσταση και στο timer: Σειρά = single, Στόχος = η διόρθωση,
Ετικέτα = r<γύρος>.

Το seed το διαλέγεις εσύ ΠΡΙΝ ξεκινήσεις και το γράφεις στο docs/log.md μαζί με το
αποτέλεσμα. Με το ίδιο seed και τον ίδιο κατάλογο βγαίνει πάντα η ίδια σειρά.

    python src/practice_schedule.py --seed 2612
    python src/practice_schedule.py --seed 2612 --repeats 4
    python src/practice_schedule.py --seed 2612 --pairs
    python src/practice_schedule.py --seed 2612 --pairs --pair-repeats 3

Με --pairs βγάζει τη σειρά των runs ζευγών (decisions.md, 18): σε κάθε επανάληψη
υπάρχουν όλα τα διατεταγμένα ζεύγη (π.χ. F01 μετά F02 και F02 μετά F01), σε τυχαία
σειρά. Στο timer: Σειρά = pair, Στόχος = οι δύο διορθώσεις, Ετικέτα = η ετικέτα του
πίνακα. Το timer δεν επιβάλλει ποια διόρθωση γίνεται πρώτη: η σειρά της λύσης
φαίνεται στο analyze_practice.py και πρέπει να ταιριάζει με την ετικέτα.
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


def make_pair_schedule(fix_ids, repeats, seed):
    """Κάθε επανάληψη έχει όλα τα διατεταγμένα ζεύγη μία φορά, σε τυχαία σειρά.
    Χωριστή γεννήτρια από των ατομικών runs, ώστε να μη αλλάζει η σειρά τους."""
    rng = random.Random(f"pairs-{seed}")
    ordered = [(a, b) for a in fix_ids for b in fix_ids if a != b]
    return [rng.sample(ordered, len(ordered)) for _ in range(repeats)]


def short(fix_id):
    return fix_id.split("_")[0]


def print_pair_schedule(fix_ids, repeats, seed):
    schedule = make_pair_schedule(fix_ids, repeats, seed)
    total = sum(len(block) for block in schedule)
    print(f"seed={seed} pair_repeats={repeats} πεδίο={','.join(fix_ids)} ({total} runs ζευγών)\n")
    print("Timer: Σειρά = pair. Στόχος = οι δύο διορθώσεις. Ετικέτα = όπως στον πίνακα.")
    print("Η πρώτη διόρθωση της ετικέτας γίνεται πρώτη.\n")
    print("| Επανάληψη | # | Πρώτη | Δεύτερη | Στόχος | Ετικέτα |")
    print("|---|---|---|---|---|---|")
    n = 0
    for r, block in enumerate(schedule, 1):
        for a, b in block:
            n += 1
            sa, sb = short(a), short(b)
            print(f"| {r} | {n} | {sa} | {sb} | {sa},{sb} | p{r}_{sa}-{sb} |")


def main():
    parser = argparse.ArgumentParser(description="Τυχαία σειρά ατομικών runs ανά γύρο.")
    parser.add_argument("--seed", type=int, required=True,
                        help="ακέραιος που διαλέγεις εσύ πριν ξεκινήσεις")
    parser.add_argument("--repeats", type=int,
                        help="πόσοι γύροι (προεπιλογή: practice.repeats από το config.yaml)")
    parser.add_argument("--pairs", action="store_true",
                        help="σειρά των runs ζευγών αντί των ατομικών")
    parser.add_argument("--pair-repeats", type=int,
                        help="πόσες επαναλήψεις ανά ζεύγος (προεπιλογή: practice.pair_repeats)")
    args = parser.parse_args()

    if args.pairs:
        pair_repeats = args.pair_repeats
        if pair_repeats is None:
            with open(CONFIG_FILE, encoding="utf-8") as f:
                pair_repeats = (yaml.safe_load(f).get("practice") or {}).get("pair_repeats")
        if not pair_repeats:
            sys.exit("Δεν υπάρχει practice.pair_repeats στο config.yaml, δώσε --pair-repeats.")
        print_pair_schedule([f["id"] for f in checks.load_fixes()], pair_repeats, args.seed)
        return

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
