"""
Χρονόμετρο για τις δοκιμές στους κλώνους.

Πατάς Start μία φορά. Μετά το πρόγραμμα ελέγχει μόνο του κάθε λίγα δευτερόλεπτα
το site (με τους ελέγχους του checks.py) και κρατάει τη στιγμή που λύθηκε η κάθε
διόρθωση. Το Pause σταματάει το ρολόι όσο περιμένεις κάτι που δεν μετράει.

    python src/timer_app.py

Γράφει τρία αρχεία στο data/timings/ για κάθε δοκιμή:
    <δοκιμή>_events.csv   ό,τι έγινε, με την ώρα του
    <δοκιμή>_summary.csv  ένας χρόνος ανά διόρθωση
    <δοκιμή>_states.csv   η κατάσταση ΟΛΩΝ των διορθώσεων σε κάθε γύρο ελέγχου

Στόχος και παρατήρηση: στο πεδίο "Στόχος" γράφεις ποιες διορθώσεις δουλεύεις σε
αυτή τη δοκιμή (π.χ. F02, ή F01,F03). Το all_solved αφορά μόνο αυτές. Οι
υπόλοιπες του πεδίου παρατηρούνται σε κάθε γύρο: αν λυθεί κάποια χωρίς να τη
δουλέψεις, γράφεται side_effect_solved (επικάλυψη). Όσες έχουν λυθεί
εξακολουθούν να ελέγχονται: αν χαλάσουν ξανά, γράφεται broken_again.
"""
import csv
import hashlib
import queue
import re
import subprocess
import threading
import time
from datetime import datetime
from pathlib import Path

import checks

ROOT = Path(__file__).resolve().parents[1]
TIMINGS_DIR = ROOT / "data" / "timings"
PROTOCOL_FILE = ROOT / "docs" / "protocol.md"

POLL_SECONDS = 15   # κάθε πόσο ελέγχει το site
CONFIRM = 2         # πόσους συνεχόμενους επιτυχημένους ελέγχους θέλει για "λύθηκε"


def now():
    return time.time()


def iso(t):
    return datetime.fromtimestamp(t).isoformat(timespec="seconds")


def mmss(seconds):
    seconds = int(round(seconds))
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


def file_hash(path):
    """Σύντομο αποτύπωμα ενός αρχείου, για να φαίνεται αν άλλαξε μεταξύ δοκιμών."""
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:10]
    except OSError:
        return "none"


def code_version():
    """Το commit του κώδικα και αν υπάρχουν αλλαγές που δεν έγιναν commit
    (μόνο στους φακέλους src και catalog)."""
    def git(*args):
        out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True,
                             text=True, timeout=10)
        return out.stdout.strip() if out.returncode == 0 else None
    try:
        commit = git("rev-parse", "--short", "HEAD")
        changes = git("status", "--porcelain", "--untracked-files=no", "--", "src", "catalog")
    except (OSError, subprocess.SubprocessError):
        return "unknown", "unknown"
    if commit is None:
        return "unknown", "unknown"
    return commit, ("yes" if changes else "no")


def short(fix_id):
    """F01_routing -> F01"""
    return fix_id.split("_")[0]


def resolve_targets(text, fixes):
    """Από κείμενο όπως "F01, F03" βγάζει τα πλήρη id. Κενό = όλες οι διορθώσεις."""
    ids = [f["id"] for f in fixes]
    tokens = [t for t in re.split(r"[,\s+]+", text.strip()) if t]
    if not tokens:
        return ids
    out = []
    for tok in tokens:
        hits = [i for i in ids if i.upper().startswith(tok.upper())]
        if len(hits) != 1:
            raise ValueError(f"Άγνωστη ή ασαφής διόρθωση: {tok}")
        if hits[0] not in out:
            out.append(hits[0])
    return out


class Session:
    """Μία δοκιμή: ένας κλώνος, μία σειρά (model / semrush / practice / single / pair).

    Ελέγχονται πάντα όλες οι in-scope διορθώσεις (self.fixes). Στόχος
    (self.targets) είναι όσες δουλεύεις: το all_solved αφορά μόνο αυτές."""

    def __init__(self, site, clone, order, audit_id=None, fixes=None,
                 targets=None, label=""):
        self.site = site
        self.clone = clone
        self.order = order
        self.audit_id = audit_id
        self.fixes = fixes if fixes is not None else checks.load_fixes()
        self.audit_paths = checks.load_audit_paths(audit_id)

        ids = [f["id"] for f in self.fixes]
        self.targets = list(targets) if targets else list(ids)
        unknown = [t for t in self.targets if t not in ids]
        if unknown:
            raise ValueError(f"Στόχοι εκτός πεδίου: {unknown}")
        self.label = label

        suffix = ""
        if len(self.targets) < len(ids):
            suffix += "_" + "-".join(short(t) for t in self.targets)
        if label:
            suffix += "_" + re.sub(r"[^\w.-]", "", label)
        self.id = datetime.now().strftime("%Y%m%d_%H%M%S") + f"_{clone}_{order}{suffix}"
        self.lock = threading.Lock()
        self.events = []
        self.states_log = []       # μία γραμμή ανά διόρθωση σε κάθε γύρο ελέγχου
        self.round = 0             # αριθμός γύρου ελέγχου (0 = αρχικός έλεγχος)
        self.start_time = None
        self.stop_time = None
        self.pauses = []           # [(αρχή, τέλος ή None)]
        self.state = {}            # fix_id -> στοιχεία για την οθόνη
        self.all_solved_at = None  # η στιγμή που λύθηκε και η τελευταία διόρθωση του πεδίου

        for f in self.fixes:
            self.state[f["id"]] = {
                "baseline_ok": None,   # ήταν ήδη λυμένο στην αρχή;
                "passed": 0, "total": 0, "detail": "",
                "streak": 0,           # συνεχόμενοι επιτυχημένοι έλεγχοι
                "first_pass": None,    # πρώτη φορά που πέρασε
                "first_round": None,   # σε ποιον γύρο ελέγχου πέρασε πρώτη φορά
                "solved_at": None,     # επιβεβαιωμένη λύση (= first_pass)
                "fail_streak": 0,      # συνεχόμενες αποτυχίες αφού λύθηκε
                "first_fail": None,
                "broken": False,       # έχει χαλάσει ξανά αυτή τη στιγμή;
                "times_broken": 0,     # πόσες φορές χάλασε ξανά
            }

    # --- χρόνος ---

    def paused(self):
        return bool(self.pauses) and self.pauses[-1][1] is None

    def net(self, t):
        """Καθαρός χρόνος από την αρχή μέχρι τη στιγμή t, χωρίς τις παύσεις."""
        if self.start_time is None:
            return 0.0
        paused = 0.0
        for a, b in self.pauses:
            b = b if b is not None else t
            if a < t:
                paused += min(b, t) - a
        return (t - self.start_time) - paused

    # --- καταγραφή ---

    def log(self, event, fix_id="", detail="", t=None):
        t = t if t is not None else now()
        self.events.append({
            "time": iso(t),
            "net_seconds": round(self.net(t), 1),
            "event": event,
            "fix": fix_id,
            "detail": detail,
        })

    # --- ενέργειες ---

    def start(self):
        commit, dirty = code_version()
        run_info = (f"code={commit} uncommitted_changes={dirty} "
                    f"fixes_yaml={file_hash(checks.FIXES_FILE)} "
                    f"protocol={file_hash(PROTOCOL_FILE)} "
                    f"scope={','.join(f['id'] for f in self.fixes)} "
                    f"targets={','.join(self.targets)} label={self.label or '-'}")
        with self.lock:
            self.start_time = now()
            self.log("start", detail=f"site={self.site} clone={self.clone} order={self.order}")
            self.log("run_info", detail=run_info)
        # αρχικός έλεγχος: τι είναι ήδη λυμένο πριν ξεκινήσεις
        for f in self.fixes:
            passed, total, detail = checks.run_check(self.site, f, self.audit_paths)
            with self.lock:
                s = self.state[f["id"]]
                s.update(passed=passed, total=total, detail=detail)
                s["baseline_ok"] = checks.is_solved(passed, total)
                self.log("baseline", f["id"], f"{passed}/{total} {detail}")
                self._snap(f["id"], passed, total, s["baseline_ok"], now(), detail)

    def pause(self):
        with self.lock:
            if not self.paused():
                self.pauses.append((now(), None))
                self.log("pause")

    def resume(self):
        with self.lock:
            if self.paused():
                a, _ = self.pauses[-1]
                self.pauses[-1] = (a, now())
                self.log("resume")

    def note(self, text):
        with self.lock:
            self.log("note", detail=text)

    def _snap(self, fid, passed, total, ok, t, detail=""):
        """Γράφει την κατάσταση μιας διόρθωσης σε αυτόν τον γύρο (καλείται με το lock)."""
        self.states_log.append({
            "time": iso(t), "net_seconds": round(self.net(t), 1), "round": self.round,
            "fix": fid, "role": "target" if fid in self.targets else "observed",
            "passed": passed, "total": total, "solved": int(bool(ok)), "detail": detail,
        })

    def poll(self):
        """Ένας γύρος ελέγχων. Ελέγχονται ΟΛΕΣ οι διορθώσεις του πεδίου, και οι
        λυμένες (για να φανεί αν κάποια χαλάει ξανά, χωρίς να αλλάζει το solved_at).
        Επιστρέφει τις διορθώσεις που μόλις λύθηκαν."""
        newly = []
        self.round += 1
        for f in self.fixes:
            fid = f["id"]
            s = self.state[fid]
            t = now()
            passed, total, detail = checks.run_check(self.site, f, self.audit_paths)
            ok = checks.is_solved(passed, total)
            with self.lock:
                if (passed, total) != (s["passed"], s["total"]):
                    self.log("progress", fid, f"{passed}/{total} {detail}", t)
                s.update(passed=passed, total=total, detail=detail)
                self._snap(fid, passed, total, ok, t, detail)

                if s["solved_at"] is not None or s["baseline_ok"]:
                    # ήδη λυμένο: μόνο παρακολούθηση. Χρειάζονται CONFIRM
                    # συνεχόμενες αποτυχίες, για να μην μετρήσει ένα προσωρινό σφάλμα.
                    if ok:
                        s["fail_streak"] = 0
                        if s["broken"]:
                            s["broken"] = False
                            self.log("ok_again", fid, detail, t)
                    else:
                        if s["fail_streak"] == 0:
                            s["first_fail"] = t
                        s["fail_streak"] += 1
                        if s["fail_streak"] >= CONFIRM and not s["broken"]:
                            s["broken"] = True
                            s["times_broken"] += 1
                            self.log("broken_again", fid, detail, s["first_fail"])
                    continue

                if ok:
                    if s["streak"] == 0:
                        s["first_pass"] = t
                        s["first_round"] = self.round
                    s["streak"] += 1
                    if s["streak"] >= CONFIRM:
                        s["solved_at"] = s["first_pass"]
                        self.log("solved", fid, detail, s["solved_at"])
                        if fid not in self.targets:
                            self.log("side_effect_solved", fid,
                                     "λύθηκε χωρίς να είναι στόχος", s["solved_at"])
                        newly.append(fid)
                else:
                    s["streak"] = 0
                    s["first_pass"] = None
                    s["first_round"] = None
        self._check_all_solved()
        return newly

    def _check_all_solved(self):
        """Γράφει το γεγονός all_solved μία φορά, όταν κάθε διόρθωση-στόχος
        είναι λυμένη (ή ήταν ήδη λυμένη στην αρχή). Χωρίς επιλογή στόχων, οι
        στόχοι είναι όλες οι διορθώσεις του πεδίου. Η ώρα του γεγονότος είναι η
        λύση της τελευταίας διόρθωσης, όχι η στιγμή που πατάς Stop."""
        with self.lock:
            if self.all_solved_at is not None:
                return
            states = [self.state[t] for t in self.targets]
            if not all(s["solved_at"] is not None or s["baseline_ok"] for s in states):
                return
            solved_times = [s["solved_at"] for s in states if s["solved_at"] is not None]
            if not solved_times:
                return   # όλες ήταν ήδη λυμένες, δεν υπάρχει τι να μετρηθεί
            self.all_solved_at = max(solved_times)
            self.log("all_solved", detail=f"net={mmss(self.net(self.all_solved_at))}",
                     t=self.all_solved_at)

    def stop(self):
        with self.lock:
            if self.paused():
                a, _ = self.pauses[-1]
                self.pauses[-1] = (a, now())
            self.stop_time = now()
            self.log("stop")
        return self.save()

    # --- αρχεία ---

    def summary_rows(self):
        """Ένας χρόνος ανά διόρθωση, με τη σειρά που λύθηκαν.
        Ο χρόνος μιας διόρθωσης μετράει από τη λύση της προηγούμενης (ή την αρχή)."""
        solved = [(fid, s) for fid, s in self.state.items() if s["solved_at"] is not None]
        solved.sort(key=lambda x: x[1]["solved_at"])
        by_round = {}
        for fid, s in solved:
            by_round.setdefault(s["first_round"], []).append(fid)

        def extra(fid, s):
            same = [x for x in by_round.get(s["first_round"], []) if x != fid] \
                if s["solved_at"] is not None else []
            return {
                "role": "target" if fid in self.targets else "observed",
                "same_poll_as": " ".join(short(x) for x in same),
                "times_broken": s["times_broken"],
                "targets": " ".join(short(t) for t in self.targets),
                "label": self.label,
            }

        rows, previous = [], 0.0
        for rank, (fid, s) in enumerate(solved, 1):
            at = self.net(s["solved_at"])
            rows.append({
                "session": self.id, "clone": self.clone, "order": self.order,
                "fix": fid, "solved_rank": rank,
                "solved_time": iso(s["solved_at"]),
                "net_from_start_s": round(at, 1),
                "net_duration_s": round(at - previous, 1),
                "baseline_ok": s["baseline_ok"], "detail": s["detail"],
                **extra(fid, s),
            })
            previous = at
        for fid, s in self.state.items():
            if s["solved_at"] is None:
                rows.append({
                    "session": self.id, "clone": self.clone, "order": self.order,
                    "fix": fid, "solved_rank": "",
                    "solved_time": "", "net_from_start_s": "", "net_duration_s": "",
                    "baseline_ok": s["baseline_ok"],
                    "detail": ("ήταν ήδη λυμένο στην αρχή: " if s["baseline_ok"] else "δεν λύθηκε: ")
                              + s["detail"],
                    **extra(fid, s),
                })
        return rows

    def save(self):
        TIMINGS_DIR.mkdir(parents=True, exist_ok=True)
        events_file = TIMINGS_DIR / f"{self.id}_events.csv"
        summary_file = TIMINGS_DIR / f"{self.id}_summary.csv"
        states_file = TIMINGS_DIR / f"{self.id}_states.csv"
        with self.lock:
            with open(events_file, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=["time", "net_seconds", "event", "fix", "detail"])
                w.writeheader()
                w.writerows(self.events)
            rows = self.summary_rows()
            with open(summary_file, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader()
                w.writerows(rows)
            with open(states_file, "w", newline="", encoding="utf-8-sig") as f:
                w = csv.DictWriter(f, fieldnames=["time", "net_seconds", "round", "fix",
                                                  "role", "passed", "total", "solved", "detail"])
                w.writeheader()
                w.writerows(self.states_log)
        return events_file, summary_file, states_file


# --- το παράθυρο ----------------------------------------------------------------

def run_gui():
    import tkinter as tk
    from tkinter import messagebox, ttk

    root = tk.Tk()
    root.title("seo-fix-planner χρονόμετρο")
    root.attributes("-topmost", True)

    session = None
    updates = queue.Queue()
    worker_stop = threading.Event()

    # πεδία
    form = ttk.Frame(root, padding=8)
    form.pack(fill="x")
    site_var = tk.StringVar(value="https://clone1.edge.dmsm2026.neuroverse.gr")
    clone_var = tk.StringVar(value="clone1")
    order_var = tk.StringVar(value="model")
    audit_var = tk.StringVar(value="")
    targets_var = tk.StringVar(value="")
    label_var = tk.StringVar(value="")
    for i, (label, var) in enumerate([("Site", site_var), ("Κλώνος", clone_var),
                                      ("Audit id (προαιρ.)", audit_var),
                                      ("Στόχος (π.χ. F02 ή F01,F03· κενό = όλες)", targets_var),
                                      ("Ετικέτα (π.χ. r1)", label_var)]):
        ttk.Label(form, text=label).grid(row=i, column=0, sticky="w")
        ttk.Entry(form, textvariable=var, width=45).grid(row=i, column=1, sticky="we")
    ttk.Label(form, text="Σειρά").grid(row=5, column=0, sticky="w")
    ttk.Combobox(form, textvariable=order_var,
                 values=["model", "semrush", "practice", "single", "pair"],
                 state="readonly", width=12).grid(row=5, column=1, sticky="w")

    # κουμπιά και ρολόι
    bar = ttk.Frame(root, padding=(8, 0))
    bar.pack(fill="x")
    start_btn = ttk.Button(bar, text="Start")
    pause_btn = ttk.Button(bar, text="Pause", state="disabled")
    stop_btn = ttk.Button(bar, text="Stop", state="disabled")
    for b in (start_btn, pause_btn, stop_btn):
        b.pack(side="left", padx=2)
    clock = ttk.Label(bar, text="00:00", font=("Segoe UI", 16, "bold"))
    clock.pack(side="right")

    # πίνακας διορθώσεων
    cols = ("status", "progress", "time", "detail")
    tree = ttk.Treeview(root, columns=cols, show="tree headings", height=7)
    tree.heading("#0", text="Διόρθωση")
    tree.heading("status", text="Κατάσταση")
    tree.heading("progress", text="Πρόοδος")
    tree.heading("time", text="Λύθηκε στο")
    tree.heading("detail", text="Λεπτομέρεια")
    tree.column("#0", width=215)
    tree.column("status", width=90)
    tree.column("progress", width=65, anchor="center")
    tree.column("time", width=90, anchor="center")
    tree.column("detail", width=280)
    tree.pack(fill="both", expand=True, padx=8, pady=6)

    # σημειώσεις
    note_bar = ttk.Frame(root, padding=(8, 0, 8, 8))
    note_bar.pack(fill="x")
    note_var = tk.StringVar()
    ttk.Entry(note_bar, textvariable=note_var).pack(side="left", fill="x", expand=True)
    note_btn = ttk.Button(note_bar, text="Σημείωση", state="disabled")
    note_btn.pack(side="left", padx=(4, 0))

    def refresh_table():
        if session is None:
            return
        tree.delete(*tree.get_children())
        with session.lock:
            for fid, s in session.state.items():
                if s["broken"]:
                    status = "ΧΑΛΑΣΕ ξανά"
                elif s["baseline_ok"]:
                    status = "ήδη λυμένο"
                elif s["solved_at"] is not None:
                    status = "ΛΥΘΗΚΕ" + ("" if fid in session.targets else " (παρενέργεια)")
                elif s["baseline_ok"] is None:
                    status = "έλεγχος..."
                else:
                    status = "ανοιχτό" if fid in session.targets else "παρατήρηση"
                t = mmss(session.net(s["solved_at"])) if s["solved_at"] else ""
                tree.insert("", "end", text=fid,
                            values=(status, f"{s['passed']}/{s['total']}", t, s["detail"]))

    def tick():
        if session is not None and session.start_time is not None:
            end = session.stop_time or now()
            clock.config(text=mmss(session.net(end)) + ("  (παύση)" if session.paused() else ""))
        try:
            while True:
                kind, payload = updates.get_nowait()
                if kind == "solved":
                    root.bell()
                refresh_table()
                if kind == "all_solved":
                    if session.order in ("single", "pair"):
                        tail = "Πάτα Stop και μετά κάνε την επαναφορά του κλώνου."
                    else:
                        tail = ("Κάνε Pause, ξεκίνα το re-audit στο Semrush "
                                "και μετά πάτα Stop.")
                    messagebox.showinfo(
                        "Οι στόχοι λύθηκαν",
                        f"Καθαρός χρόνος της δοκιμής: {payload}\n\n{tail}")
                if kind == "already":
                    messagebox.showwarning(
                        "Ήδη λυμένα",
                        "Αυτά φαίνονται λυμένα πριν ξεκινήσεις:\n" + "\n".join(payload) +
                        "\n\nΑν ο κλώνος έπρεπε να έχει το πρόβλημα, έλεγξέ τον πριν συνεχίσεις.")
        except queue.Empty:
            pass
        root.after(500, tick)

    def worker():
        session.start()
        updates.put(("refresh", None))
        already = [fid for fid, s in session.state.items() if s["baseline_ok"]]
        if already:
            updates.put(("already", already))
        announced = False
        while not worker_stop.is_set():
            for fid in session.poll():
                updates.put(("solved", fid))
            if session.all_solved_at is not None and not announced:
                announced = True
                updates.put(("all_solved", mmss(session.net(session.all_solved_at))))
            updates.put(("refresh", None))
            worker_stop.wait(POLL_SECONDS)

    def on_start():
        nonlocal session
        site = site_var.get().strip()
        if not site.startswith("http"):
            messagebox.showerror("Site", "Το site πρέπει να αρχίζει με https://")
            return
        try:
            targets = resolve_targets(targets_var.get(), checks.load_fixes())
            session = Session(site, clone_var.get().strip() or "clone",
                              order_var.get(), audit_var.get().strip() or None,
                              targets=targets, label=label_var.get().strip())
        except ValueError as e:
            messagebox.showerror("Στόχος", str(e))
            return
        start_btn.config(state="disabled")
        pause_btn.config(state="normal")
        stop_btn.config(state="normal")
        note_btn.config(state="normal")
        worker_stop.clear()
        threading.Thread(target=worker, daemon=True).start()

    def on_pause():
        if session.paused():
            session.resume()
            pause_btn.config(text="Pause")
        else:
            session.pause()
            pause_btn.config(text="Resume")

    def on_stop():
        if not messagebox.askyesno("Stop", "Τέλος της δοκιμής;"):
            return
        worker_stop.set()
        events_file, summary_file, states_file = session.stop()
        refresh_table()
        for b in (pause_btn, stop_btn, note_btn):
            b.config(state="disabled")
        messagebox.showinfo("Αποθηκεύτηκε",
                            f"{events_file.name}\n{summary_file.name}\n{states_file.name}"
                            "\n\nστο data/timings/")

    def on_note():
        text = note_var.get().strip()
        if text and session is not None:
            session.note(text)
            note_var.set("")

    start_btn.config(command=on_start)
    pause_btn.config(command=on_pause)
    stop_btn.config(command=on_stop)
    note_btn.config(command=on_note)

    def on_close():
        if session is not None and session.stop_time is None and session.start_time is not None:
            if not messagebox.askyesno("Κλείσιμο", "Η δοκιμή τρέχει. Να αποθηκευτεί και να κλείσει;"):
                return
            worker_stop.set()
            session.stop()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)
    tick()
    root.mainloop()


if __name__ == "__main__":
    run_gui()
