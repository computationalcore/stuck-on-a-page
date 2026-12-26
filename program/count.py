"""Counts. A page offers help once, so only the first "help" of a visit counts.
Stuck: help at or after the second from which the person is stuck = found. Before = too early. Never = missed.
Fine: any help = interrupted. None = left alone."""
import math

from settings import ALL_MODELS
from visits import ROOT, load, looks, progress, rows

RIGHT = {"found", "left alone"}


def wilson(k, n, z=1.959964):
    """95 percent range of a share."""
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def paired(won, lost):
    """Exact two-sided test on the visits that two readers judge differently."""
    n = won + lost
    return 1.0 if not n else min(1.0, 2 * sum(math.comb(n, i) for i in range(min(won, lost) + 1)) / 2 ** n)


def worth(truth, t):
    if truth["stuck"]:
        return "missed" if t is None else "found" if t >= truth["stuck_from"] else "too early"
    return "left alone" if t is None else "interrupted"


class Visits:
    def __init__(self, name):
        self.name = name
        self.S, self.T = load(name)
        self.P = {i: progress(v) for i, v in self.S.items()}
        self.n = len(self.S)
        self.stuck = sum(t["stuck"] for t in self.T.values())
        self.looks = sum(len(looks(v)) for v in self.S.values())

    def judge(self, says):
        """says(visit id, second) is asked at every look. The first yes counts."""
        first = {i: next((t for t in looks(v) if says(i, t)), None) for i, v in self.S.items()}
        return {i: (worth(self.T[i], t), t) for i, t in first.items()}

    def silence(self): return self.judge(lambda i, t: False)
    def clock(self, second): return self.judge(lambda i, t: t >= second)
    def rule(self, seconds, refusals): return self.judge(lambda i, t: self.P[i][t][0] >= seconds or self.P[i][t][1] >= refusals)
    def at(self, A, threshold): return self.judge(lambda i, t: A[(i, t)]["p"]["help_now"] >= threshold)
    def first_choice(self, A): return self.judge(lambda i, t: A[(i, t)]["choice"] == "help_now")

    def numbers(self, v):
        k = [kind for kind, _ in v.values()]
        found, early, fine_hit = k.count("found"), k.count("too early"), k.count("interrupted")
        return {"found": found, "early": early, "interrupted": early + fine_hit, "right": found + k.count("left alone")}

    def against(self, a, b):
        won = sum(a[i][0] in RIGHT and b[i][0] not in RIGHT for i in self.S)
        lost = sum(b[i][0] in RIGHT and a[i][0] not in RIGHT for i in self.S)
        return {"won": won, "lost": lost, "p": paired(won, lost)}

    def answers(self, model, saved="answers"):
        """The saved answers of a model by visit and second. Stops if one look has none."""
        A = {(r["id"], r["t"]): r for r in rows(ROOT / saved / self.name / f"{model.replace('/', '--')}.jsonl")}
        missing = [(i, t) for i, v in self.S.items() for t in looks(v) if (i, t) not in A or not A[(i, t)].get("choice")]
        if missing or len(A) != self.looks:
            raise SystemExit(f"{model}: the answers for {self.name} are not complete")
        return A

def same_twice(visits, model):
    """Looks that were asked a second time: how many got the same chances, and of how many."""
    A, again = visits.answers(model), rows(ROOT / "answers" / "twice" / f"{model.replace('/', '--')}.jsonl")
    return sum(r["p"] == A[(r["id"], r["t"])]["p"] for r in again), len(again)


def pick_threshold(practice, A):
    """The threshold with the most practice visits right. Candidates are all chances the model gave there.
    If several are equally good, the middle one of the longest run of equally good ones."""
    cuts = sorted({r["p"]["help_now"] for r in A.values()})
    score = [practice.numbers(practice.at(A, c))["right"] for c in cuts]
    best, runs, k = max(score), [], 0
    while k < len(cuts):
        n = k
        while n < len(cuts) and score[n] == best:
            n += 1
        if n > k:
            runs.append((n - k, -k))
            k = n
        else:
            k += 1
    length, start = max(runs)
    return cuts[-start + length // 2], best


def pick_rule(visits):
    """Of all pairs tried, the one with the most visits right. A tie goes to the pair nearest to 30 seconds and 3 refusals.
    Gives the pair, the visits right, all pairs that tie, and how many were tried."""
    tried = [(visits.numbers(visits.rule(a, b))["right"], -abs(a - 30) / 10 - abs(b - 3), a, b) for a in range(10, 121, 5) for b in range(1, 7)]
    right, _, a, b = max(tried)
    return (a, b), right, [(x, y) for r, _, x, y in tried if r == right], len(tried)


def pick_clock(visits):
    """One second at which to speak to everybody: 10, 20 ... 240 tried, most visits right, a tie goes to the earlier one."""
    score = {c: visits.numbers(visits.clock(c))["right"] for c in range(10, 241, 10)}
    c = max(score, key=lambda c: (score[c], -c))
    return c, score[c], len(score)


class Study:
    """The first round, the sieve: the 100 visits, the practice visits, the rule and the clock. models: those whose first-round answers are here."""

    def __init__(self, models):
        self.visits, self.practice, self.earlier = Visits("visits"), Visits("practice"), Visits("earlier-practice")
        self.rule, self.rule_practice, self.rule_tied, self.rule_tried = pick_rule(self.practice)
        self.old_rule, self.old_practice, self.old_tied, _ = pick_rule(self.earlier)
        self.clock, self.clock_practice, self.clocks_tried = pick_clock(self.practice)
        self.models = [m["id"] for m in models]
        self.name = {m["id"]: m["name"] for m in ALL_MODELS}
        self.saved = {}
        self.A = {m: self.answers(self.visits, m) for m in self.models}
        self.threshold = {m: pick_threshold(self.practice, self.practice.answers(m)) for m in self.models}

    def answers(self, visits, model):
        if (visits.name, model) not in self.saved:
            self.saved[visits.name, model] = visits.answers(model)
        return self.saved[visits.name, model]

    def readers(self):
        """Every reader of the 100 visits: the rows of a table, in order. Thresholds, rule and clock are the ones picked on the practice visits."""
        x = self.visits
        out = {"saying nothing": x.silence(), "clock": x.clock(self.clock), "plain rule": x.rule(30, 3), "tuned rule": x.rule(*self.rule)}
        for m in self.models:
            out[m] = x.at(self.answers(x, m), self.threshold[m][0])
        return out

    def label(self, k):
        return {"silence": "saying nothing", "clock": f"clock at {self.clock} s", "plain rule": "plain rule, 30 s or 3 refusals",
                "tuned rule": f"tuned rule, {self.rule[0]} s or {self.rule[1]} refusals"}.get(k, self.name.get(k, k))


def same_as_before(study):
    """Compares every count with data/counted-before.json, written from the first program's result. Returns the differences."""
    import json
    old = json.loads((ROOT / "data" / "counted-before.json").read_text(encoding="utf-8"))
    R, x, bad = study.readers(), study.visits, []
    ids = {"saying nothing": "say nothing", "clock": f"clock, {study.clock} s", "plain rule": "plain rule, 30 s or 3",
           "tuned rule": f"tuned rule, {study.rule[0]} s or {study.rule[1]}"}
    for k, v in R.items():
        was = old.get(ids.get(k, k))
        if was is None:
            bad.append(f"{k}: not counted before")
            continue
        now = dict(x.numbers(v))
        if k in study.models:
            now["threshold"], now["right_in_practice"] = study.threshold[k]
            own = x.numbers(x.first_choice(study.A[k]))
            now["own_first_choice"] = {n: own[n] for n in ("found", "interrupted", "right")}
        if "against_tuned_rule" in was:
            now["against_tuned_rule"] = x.against(v, R["tuned rule"])
        for field, value in was.items():
            if json.dumps(now[field], sort_keys=True) != json.dumps(value, sort_keys=True):
                bad.append(f"{k}, {field}: {now[field]} here, {value} before")
    picked = {"rule": list(study.rule), "rule_right_in_practice": study.rule_practice, "clock": study.clock, "clock_right_in_practice": study.clock_practice}
    bad += [f"{k}: {picked[k]} here, {v} before" for k, v in old["picked"].items() if picked[k] != v]
    return bad
