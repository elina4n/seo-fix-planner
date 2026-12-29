"""
Προσομοίωση του σχεδίου practice (docs/decisions.md, 24).

Ρωτά: αν ο χρόνος κάθε run έχει θόρυβο, και ίσως και μάθηση, πόσες σχέσεις μεταξύ
διορθώσεων δηλώνει λανθασμένα ο κανόνας δήλωσης, και πόσο συχνά πιάνει μια πραγματική;

    python src/sim_practice.py
    python src/sim_practice.py --sigma 0.1 0.2 --k 2 2.5 3 --trials 2000

ΜΟΝΤΕΛΟ (δικό μου, υποθέσεις και όχι δεδομένα):
  χρόνος = μ · (1 + L·exp(-e/τ)) · exp(N(0, σ)),
  όπου μ = λεπτά του καταλόγου, e = πόσες φορές έχει γίνει ήδη η διόρθωση,
  L = πόσο πιο αργή είναι η πρώτη φορά, σ = θόρυβος (στην κλίμακα log).
  Μία πραγματική σχέση: η F03 μετά την F02 παίρνει (1 - eff) του χρόνου της.
  Σειρά: 3 γύροι ατομικών runs, μετά 2 επαναλήψεις σε όλα τα 12 διατεταγμένα ζεύγη.
  Η προσομοίωση εκτελεί πάντα και τις 2 επαναλήψεις. Η απόφαση για το ποιες θα γίνουν
  στην πράξη (προσαρμοστικά) υπολογίζεται από το πρώτο run κάθε ζεύγους.
ΚΑΝΟΝΕΣ:
  R0  τωρινός (17): ίδιο πρόσημο και στις 2 επαναλήψεις, βάση = ο γύρος r3
  R2  όριο k·s, βάση = γεωμετρικός μέσος r2-r3
  R3  όπως R2 και κεντράρισμα ανά στόχο (24): αφαιρείται η διάμεσος των 3 ζευγών που
      καταλήγουν στην ίδια διόρθωση, από την 1η επανάληψη
  s = ο θόρυβος των ατομικών runs (κοινή τυπική απόκλιση των log χρόνων, όλοι οι γύροι).
Ανάγνωση: «Ψευδείς» = πόσες από τις 11 ζεύγη χωρίς σχέση δηλώνονται κατά μέσο όρο ανά
practice. «Ισχύς» = πόσο συχνά δηλώνεται η πραγματική σχέση. «Runs» = 12 ατομικά + 12 πρώτες
επαναλήψεις + όσα ζεύγη ξεπέρασαν το όριο στην 1η επανάληψη.
"""
import argparse

import numpy as np

MU = np.array([15.0, 20.0, 10.0, 5.0])  # λεπτά F01..F04 από τον κατάλογο (υποθέσεις)
PAIRS = [(a, b) for a in range(4) for b in range(4) if a != b]
TRUE = (1, 2)
TARGET = np.array([b for _, b in PAIRS])


def trial(rng, sig, learn, tau, eff, k):
    done = np.zeros(4)

    def run(i, mult=1.0):
        m = 1 + learn * np.exp(-done[i] / tau)
        x = MU[i] * m * mult * np.exp(rng.normal(0, sig))
        done[i] += 1
        return x

    s = np.zeros((3, 4))
    for r in range(3):
        for i in rng.permutation(4):
            s[r, i] = run(i)
    spool = np.sqrt(np.mean(np.var(np.log(s), axis=0, ddof=1)))

    x = np.zeros((2, 12))
    for rep in range(2):
        for j in rng.permutation(12):
            a, b = PAIRS[j]
            run(a)
            x[rep, j] = run(b, (1 - eff) if PAIRS[j] == TRUE else 1.0)

    res = {}
    d3 = np.log(x) - np.log(s[2])[TARGET]
    res["R0 πρόσημο, βάση r3"] = (np.sign(d3[0]) == np.sign(d3[1]), 36)

    d = np.log(x) - np.mean(np.log(s[1:]), axis=0)[TARGET]
    ok = (np.sign(d[0]) == np.sign(d[1])) & (np.abs(d) > k * spool).all(axis=0)
    res["R2 όριο, βάση r2-r3"] = (ok, 24 + int((np.abs(d[0]) > k * spool).sum()))

    off = np.zeros(12)
    for b in range(4):
        idx = [j for j, p in enumerate(PAIRS) if p[1] == b]
        off[idx] = np.median(d[0, idx])
    dc = d - off[None, :]
    ok = (np.sign(dc[0]) == np.sign(dc[1])) & (np.abs(dc) > k * spool).all(axis=0)
    res["R3 όριο, r2-r3, κεντράρισμα"] = (ok, 24 + int((np.abs(dc[0]) > k * spool).sum()))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sigma", type=float, nargs="+", default=[0.10, 0.20, 0.30],
                    help="θόρυβος ανά run (log κλίμακα, 0.10 ≈ 10%%)")
    ap.add_argument("--learn", type=float, nargs="+", default=[0.0, 0.5],
                    help="L: πόσο πιο αργή η 1η φορά (0.5 = +50%%)")
    ap.add_argument("--tau", type=float, default=2.0, help="πόσο γρήγορα φθίνει η μάθηση")
    ap.add_argument("--eff", type=float, default=0.30, help="μείωση χρόνου της πραγματικής σχέσης")
    ap.add_argument("--k", type=float, nargs="+", default=[2.0, 2.5, 3.0])
    ap.add_argument("--trials", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=11)
    args = ap.parse_args()

    print(f"seed={args.seed} trials={args.trials} eff={args.eff} tau={args.tau}\n")
    print("| Μάθηση L | Θόρυβος σ | k | Κανόνας | Ψευδείς (από 11) | Ισχύς | Runs |")
    print("|---|---|---|---|---|---|---|")
    for learn in args.learn:
        for sig in args.sigma:
            for k in args.k:
                rng = np.random.default_rng(args.seed)
                acc = {}
                for _ in range(args.trials):
                    for name, (ok, runs) in trial(rng, sig, learn, args.tau, args.eff, k).items():
                        a = acc.setdefault(name, [0.0, 0.0, 0.0])
                        t = PAIRS.index(TRUE)
                        a[0] += ok.sum() - ok[t]
                        a[1] += ok[t]
                        a[2] += runs
                for name, v in acc.items():
                    n = args.trials
                    print(f"| {learn:g} | {sig:.0%} | {k:g} | {name} | {v[0]/n:.2f} | {v[1]/n:.2f} | {v[2]/n:.0f} |")


if __name__ == "__main__":
    main()
