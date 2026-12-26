"""The visits, the words a model gets, and the hand-made rules. Python's standard library only."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STEP = 10                                       # seconds between two looks

WORDS = {
    "open": "opened {what}", "see": "{what} came into view", "click": "clicked {what}",
    "choose": "set {what} to {value}", "type": "typed {n} characters in {what}",
    "erase": "deleted {n} characters in {what}, {left} left", "undo": "used undo in {what}",
    "paste": "pasted {n} characters into {what}", "select": "marked the words \"{value}\" on the page",
    "rest": "rested the mouse on {what}", "hide": "the page went out of sight", "show": "the page came back into sight",
    "refused": "the page did not accept {what}: \"{says}\"", "accepted": "the page accepted {what}",
}


def rows(path):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def load(name):
    """The visits of one file, with the truth apart, so that no model can be shown it by mistake."""
    visits, truth = {}, {}
    for v in rows(ROOT / "data" / f"{name}.jsonl"):
        truth[v["id"]] = v.pop("truth")
        visits[v["id"]] = v
    return visits, truth


def looks(visit):
    return range(STEP, visit["end"] + 1, STEP)


def as_list(visit, now):
    """Everything the page has seen until this second, in plain words. This is what a model was given."""
    seen = [e for e in visit["events"] if e["t"] <= now]
    lines = [f"{e['t']} s: " + WORDS[e["do"]].format(**e) for e in seen]
    quiet = f"Last action {now - seen[-1]['t']} seconds ago." if seen else "No action yet."
    return (f"The page: {visit['about']}\nDevice: {visit['device']}\nActions so far, with seconds from the start:\n"
            + "\n".join(lines) + f"\nNow: second {now}. {quiet}")


def question():
    return json.loads((ROOT / "questions.json").read_text(encoding="utf-8"))["next"]


def progress(visit):
    """At each look: seconds without progress (time away left out) and refusals since the last accepted step."""
    out = {}
    for now in looks(visit):
        views, used, quiet_from, hidden, hid, refused = set(), set(), 0, 0, None, 0
        for e in (e for e in visit["events"] if e["t"] <= now):
            do, what, step = e["do"], e.get("what"), False
            if do == "hide":
                hid = e["t"] if hid is None else hid
            elif hid is not None:
                hidden += e["t"] - hid
                hid = None
            if do == "accepted":
                step, refused = True, 0
            elif do == "refused":
                refused += 1
            elif do == "open":
                step = what not in views
                views.add(what)
            elif do in ("type", "paste", "choose"):
                step = what not in used or (do != "choose" and e["n"] >= 20)
                used.add(what)
            if step:
                quiet_from, hidden = e["t"], 0
        if hid is not None:
            hidden += now - max(hid, quiet_from)
        out[now] = (now - quiet_from - hidden, refused)
    return out
