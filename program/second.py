"""The second round: the fresh visits, counted by the rule that was fixed before the first model was asked about them.
Everything here is counted from the files in data/ and answers/round2/."""
import json, math

from count import RIGHT, Visits, paired, wilson, worth
from settings import LEAVE_OUT
from visits import ROOT, looks, rows

ALPHA = .05                 # a lead counts when p, corrected, is under this
EMPTY = .05                 # a model with more looks than this share without a valid answer is not counted
ENOUGH = 5                  # fewer counted models than this: no headline
CHOICES = {"help_now", "wait", "not_sure"}
RULE, CLOCK, SILENCE = "tuned rule", "clock", "silence"
ONSETS = ("writer", "reader a", "reader b", "middle of both")


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def valid(r):
    """One of the three choices, with a chance for "help now" from 0 to 1."""
    p = (r.get("p") or {}).get("help_now")
    return r.get("http") == 200 and r.get("choice") in CHOICES and isinstance(p, (int, float)) and not isinstance(p, bool) and math.isfinite(p) and 0 <= p <= 1


def exact(k, n, a):
    """Clopper and Pearson's range for k of n, error a in all, found by halving."""
    tail = lambda p, ks: sum(math.exp(math.lgamma(n + 1) - math.lgamma(j + 1) - math.lgamma(n - j + 1) + j * math.log(p) + (n - j) * math.log(1 - p)) for j in ks)

    def root(ks, up):
        lo, hi = 0.0, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if (tail(mid, ks) < a / 2) == up else (lo, mid)
        return (lo + hi) / 2

    return (0.0 if k == 0 else root(range(k, n + 1), True), 1.0 if k == n else root(range(0, k + 1), False))


def smallest_lead(differ, times):
    """With this many visits judged differently: the smallest lead whose corrected p is under 0.05."""
    return next((2 * won - differ for won in range((differ + 1) // 2, differ + 1) if min(1.0, paired(won, differ - won) * times) < ALPHA), None)


class Second:
    """study: gives the tuned rule and the clock, both picked on the practice visits."""

    def __init__(self, study):
        self.study = study
        x = self.x = Visits("round2")
        run = self.run = load("round2-run.json")
        self.counted = load("round2-counted.json")
        self.times = run["times"]
        self.info = {m["id"]: m for m in run["models"] if m["id"] not in LEAVE_OUT}
        self.all_shown = not run["left_out"] and len(self.info) == len(run["models"])
        marks = rows(ROOT / "data" / "round2-readers.jsonl")
        self.H = {w: {r["id"]: r for r in marks if r["reader"].lower() == w} for w in "ab"}
        self.agreed = [i for i in x.S if all(self.H[w][i]["stuck"] == x.T[i]["stuck"] for w in "ab")]
        self.onset = {"writer": lambda i: x.T[i]["stuck_from"], "reader a": lambda i: self.H["a"][i]["from"], "reader b": lambda i: self.H["b"][i]["from"],
                      "middle of both": lambda i: (self.H["a"][i]["from"] + self.H["b"][i]["from"]) / 2}
        sec, ref = study.rule
        self.F = {RULE: self.first(lambda i, t: x.P[i][t][0] >= sec or x.P[i][t][1] >= ref),
                  CLOCK: self.first(lambda i, t: t >= study.clock), SILENCE: {i: None for i in x.S}}
        self.opponents = {k: self.tell(f) for k, f in self.F.items()}
        self.looks = {(i, t) for i, v in x.S.items() for t in looks(v)}
        self.models, self.rows = {}, {}
        for m in self.info:
            self.models[m] = self.count(m)
        self.number = len(self.models)
        self.counted_ids = [m for m, v in self.models.items() if v["counted"]]
        self.meets = [m for m in self.counted_ids if self.models[m]["meets_all"]]
        self.turns = sorted(m for m in self.counted_ids if len({(d > 0) - (d < 0) for d in self.models[m]["lead_by_onset"].values()}) > 1)

    def first(self, says):
        """For each visit the second of the first yes, or None."""
        return {i: next((t for t in looks(v) if says(i, t)), None) for i, v in self.x.S.items()}

    def own_choice(self, m):
        """For each visit the first look where the model itself picked "help now", its threshold left out."""
        picked = {(r["id"], r["t"]) for r in self.rows[m] if valid(r) and r["choice"] == "help_now"}
        return self.first(lambda i, t: (i, t) in picked)

    def good(self, f, i, who="writer"):
        truth = self.x.T[i]
        if truth["stuck"]:
            truth = {**truth, "stuck_from": self.onset[who](i)}
        return worth(truth, f[i]) in RIGHT

    def tell(self, f):
        x = self.x
        kinds = [worth(x.T[i], f[i]) for i in x.S]
        right = sum(k in RIGHT for k in kinds)
        return {"right": right, "right_range": list(wilson(right, x.n)), "helped": kinds.count("found"), "too_early": kinds.count("too early"),
                "missed": kinds.count("missed"), "fine_interrupted": kinds.count("interrupted"), "interrupted": kinds.count("too early") + kinds.count("interrupted"),
                "right_by_onset": {w: sum(self.good(f, i, w) for i in self.agreed) for w in ONSETS}}

    def against(self, f, base, who="writer", ids=None):
        ids = ids if ids is not None else list(self.x.S)
        won = sum(self.good(f, i, who) and not self.good(base, i, who) for i in ids)
        return won, sum(self.good(base, i, who) and not self.good(f, i, who) for i in ids)

    def judge(self, f):
        """The six conditions, and what is told beside them."""
        c, rule, clock, silence = self.tell(f), self.opponents[RULE], self.opponents[CLOCK], self.opponents[SILENCE]
        won, lost = self.against(f, self.F[RULE])
        p = paired(won, lost)
        (wl, wu), (ll, lu) = exact(won, self.x.n, ALPHA / 2), exact(lost, self.x.n, ALPHA / 2)
        leads = {}
        for w in ONSETS:
            a, b = self.against(f, self.F[RULE], w, self.agreed)
            leads[w] = a - b
        conditions = {"more right than the rule": won > lost, "sure enough": min(1, p * self.times) < ALPHA,
                      "no more interruptions than the rule": c["interrupted"] <= rule["interrupted"], "more right than the clock": c["right"] > clock["right"],
                      "more right than silence": c["right"] > silence["right"], "ahead whoever says since when": all(v > 0 for v in leads.values())}
        return c | {"won": won, "lost": lost, "lead_points": 100 * (won - lost) / self.x.n, "lead_range_points": [100 * (wl - lu), 100 * (wu - ll)],
                    "p": p, "p_corrected": min(1, p * self.times), "lead_by_onset": leads, "conditions": conditions, "meets_all": all(conditions.values())}

    def count(self, m):
        info, path = self.info[m], ROOT / "answers" / "round2" / f"{m.replace('/', '--')}.jsonl"
        R = self.rows[m] = rows(path) if path.exists() else []
        keys = [(r["id"], r["t"]) for r in R]
        bad = {(r["id"], r["t"]) for r in R if not valid(r)}
        plain = lambda s: "".join(ch for ch in str(s).lower() if ch.isalnum())
        ok = [r for r in R if r["http"] == 200]
        why = self.run["ended"].get(m)
        if not why and not (len(keys) == len(set(keys)) and set(keys) == self.looks):
            why = f"{len(set(keys) & self.looks)} of {len(self.looks)} looks"
        if not why and len(bad) > EMPTY * len(self.looks):
            why = f"{len(bad)} looks without a valid answer"
        if not why and not ({r["model"] for r in ok} == {info["version"]} and all(plain(r["host"]) in {plain(s) for s in info["says"]} for r in ok)):
            why = "another version or host"
        out = {"group": "open", "host": info["host"], "version": info["version"], "counted": not why, "why_not": why or None, "usd": sum(r["cost"] for r in R)}
        if why:
            return out
        A = {(r["id"], r["t"]): r for r in R}
        cut = self.threshold(m)

        def says(empty):
            # a look without a valid answer is no offer of help. "empty" asks what would follow if it had been one
            return self.first(lambda i, t: empty if (i, t) in bad else A[(i, t)]["p"]["help_now"] >= cut)

        f1, f2 = says(False), says(True)
        c = self.judge(f1)
        return out | c | {"threshold": cut, "looks_without_answer": len(bad), "visits_touched_by_them": sum(f1[i] != f2[i] for i in self.x.S),
                          "same_verdict_if_they_were_help": self.judge(f2)["meets_all"] == c["meets_all"]}

    def threshold(self, m):
        """Picked on the practice visits. Picked again here where the practice answers are in the folder."""
        given = self.info[m]["threshold"]
        if m in self.study.threshold and self.study.threshold[m][0] != given:
            raise SystemExit(f"{m}: the threshold picked here is {self.study.threshold[m][0]}, the run used {given}")
        return given

    def headline(self):
        k, n = len(self.counted_ids), self.x.n
        if k < ENOUGH:
            return f"No headline: only {k} of the {self.number} open models could be counted."
        if not self.meets:
            return f"None of the {k} open models met every condition on {n} invented visits."
        shown = ", and all of them are shown" if self.all_shown else ""
        return f"{len(self.meets)} of {k} open models met every condition on {n} invented visits{shown}."

    def differences(self):
        """Compares every count with what the program that ran the round counted. Returns what differs."""
        def walk(where, now, was):
            if isinstance(was, dict) and isinstance(now, dict):
                if set(was) != set(now):
                    return [f"{where}: other fields"]
                return [d for k in was for d in walk(f"{where}.{k}", now[k], was[k])]
            if isinstance(was, list) and isinstance(now, list):
                if len(was) != len(now):
                    return [f"{where}: {now} here, {was} before"]
                return [d for k, (a, b) in enumerate(zip(now, was)) for d in walk(f"{where}.{k}", a, b)]
            if isinstance(was, float) or isinstance(now, float):
                same = was is not None and now is not None and math.isclose(was, now, abs_tol=1e-9)
            else:
                same = was == now
            return [] if same else [f"{where}: {now} here, {was} before"]

        was, x = self.counted, self.x
        bad = []
        for name, now in (("visits", x.n), ("stuck", x.stuck), ("looks", x.looks), ("agreed_visits", len(self.agreed)), ("opponents", self.opponents),
                          ("rule", f"{self.study.rule[0]} s without progress or {self.study.rule[1]} refusals"), ("clock", f"second {self.study.clock}")):
            bad += walk(name, now, was[name])
        for m, now in self.models.items():
            bad += walk(m, now, was["models"].get(m, {}))
        bad += walk("order_turns_with_the_onset", self.turns, [m for m in was["order_turns_with_the_onset"] if m in self.models])
        if self.all_shown:
            bad += walk("headline", self.headline().replace(", and all of them are shown", ""), was["headline"])
        return bad
