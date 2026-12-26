"""The text of study.ipynb and the line about the visits in README.md. Every number in them is counted here from the saved answers.
check() stops the notebook when a text cell differs from what is counted now. To write the text again: python program/words.py"""
import collections, json, re

from count import Study, same_as_before, same_twice
from second import ALPHA, CLOCK, ENOUGH, EMPTY, ONSETS, RULE, SILENCE, Second, smallest_lead
from settings import ALL_MODELS, HOSTS, LEAVE_OUT, NOT_FROM_THE_FIRST_ROUND, OTHERS, READ_ON
from visits import ROOT, rows

NAME = {m["id"]: m["name"] for m in ALL_MODELS}


def first_round():
    """The models whose first-round answers are in the folder."""
    return [m for m in ALL_MODELS if m["id"] not in LEAVE_OUT and (ROOT / "answers" / "visits" / f"{m['id'].replace('/', '--')}.jsonl").exists()]


def both():
    study = Study(first_round())
    return study, Second(study)


def between(values):
    lo, hi = min(values), max(values)
    return f"{lo}" if lo == hi else f"between {lo} and {hi}"


def names(ids):
    said = [NAME[m] for m in ids]
    return ", ".join(said[:-1]) + " and " + said[-1] if len(said) > 1 else "".join(said)


def many(n, one, more=None):
    return f"{n} {one if n == 1 else more or one + 's'}"


def turn_sentence(b):
    if not b.turns:
        return ""
    lead = lambda m, who: b.models[m]["lead_by_onset"][who]
    if all(lead(m, "writer") <= 0 and all(lead(m, w) > 0 for w in ONSETS if w != "writer") for m in b.turns):
        return (f"**It depends on who says since when a person was stuck.** By the writer's seconds {names(b.turns)} get no more visits right than the rule. "
                "By the seconds of two blind readers they get more.")
    return f"**For {names(b.turns)}, the order against the rule turns** when somebody else says since when a person was stuck."


def readers_sentences(b):
    """What the readers' seconds do to the rule and to the clock."""
    o, others, text = b.opponents, [w for w in ONSETS if w != "writer"], []
    got = lambda v: [v["right_by_onset"][w] for w in others]
    three = lambda v: "{}, {} and {}".format(*got(v))
    if all(r < s for r, s in zip(got(o[RULE]), got(o[SILENCE]))):
        text.append(f"**By the readers' seconds the rule does worse than saying nothing:** it gets {three(o[RULE])}, and saying nothing gets {got(o[SILENCE])[0]}. "
                    "So being ahead of the rule there says little about a model: saying nothing is ahead of it too.")
    ahead = [sum(b.models[m]["right_by_onset"][w] > o[CLOCK]["right_by_onset"][w] for m in b.counted_ids) for w in ONSETS]
    text.append(f"The clock falls too, from {o[CLOCK]['right_by_onset']['writer']} by the writer's seconds to {three(o[CLOCK])}. "
                f"By the writer's seconds {ahead[0] or 'none'} of the {len(b.counted_ids)} models {'is' if ahead[0] <= 1 else 'are'} ahead of it, by the others {ahead[1]}, {ahead[2]} and {ahead[3]}.")
    return "\n\n".join(text)


def warning(a, b):
    return (f"All visits and people are invented: {b.x.n} visits for the main count, {a.visits.n} for the first round and {a.practice.n} practice visits.")


def summary(b):
    o, got = b.opponents, [b.models[m]["right"] for m in b.counted_ids]
    text = f"The tuned rule got {o[RULE]['right']} of {b.x.n} visits right, the clock {o[CLOCK]['right']}, saying nothing {o[SILENCE]['right']}."
    if got:
        text += f" The {many(len(got), 'open model')} got {between(got)}."
    return text


def cells(a, b):
    """The text cells by id."""
    x, y, p = b.x, a.visits, a.practice
    sec, ref = a.rule
    n, m1, o = b.number, len(a.models), b.opponents
    counted = [b.models[m] for m in b.counted_ids]
    k = len(counted)
    q = {}

    turned = turn_sentence(b)
    under = turned + ' See "Since when was a person stuck?"' if turned else ""
    q["title"] = f"""# Can an open model tell when someone is stuck on a web page?

By Vin Busquet, December 2026.

**{b.headline()}**{chr(10) * 2 + under if turned else ""}

{summary(b)}

**{warning(a, b)}** Language models of one family wrote and marked them. Nothing here says anything about real people."""

    q["conditions"] = f"""## What was asked, and what counts
A model reads, every ten seconds, the list of what an invented person has done on a web page so far. It has one offer of help in a visit: the first look at which its chance of "help now" reaches its threshold. For a stuck person the offer is right at or after the second they got stuck, before it is too early. For a fine person only no offer is right. This does not measure help that was delivered or welcome.

It is held against three things that need no model: a **tuned rule** (help after {sec} seconds without progress, time out of sight left out, or at {ref} refusals since the last accepted step), a **clock** (help to everybody at second {a.clock}, a visit that ends before gets none) and **saying nothing**.

**A model meets the conditions only if all six hold:**
1. it gets more visits right than the tuned rule,
2. luck alone would rarely do it: the p of an exact two-sided test, times {b.times} for the number of models asked, is under {ALPHA},
3. it makes no more offers that disturb (too early, and to fine people) than the rule,
4. it gets more visits right than the clock,
5. it gets more visits right than saying nothing,
6. it is ahead of the rule by each of four opinions on when a person got stuck: the writer, two blind readers, and the middle of the two readers.

The thresholds, the rule and the clock were picked on the {p.n} practice visits. They, the question, these conditions and the {x.n} visits were fixed before the first model was asked about them. You have to take that from me: nothing in this folder proves it."""

    q["beside"] = [f"""## Told beside it, deciding nothing
The range of a lead is a 95 percent range: exact ranges for the visits won and for the visits lost, 97.5 percent each, put together at their far ends."""]
    if k:
        met = ["more visits right than the tuned rule", "p, corrected, under 0.05", "no more offers that disturb", "more visits right than the clock",
               "more visits right than saying nothing", "ahead by all four opinions"]
        conditions = list(counted[0]["conditions"])
        q["beside"].append(f"Of the {k} counted models, each condition alone was met by:\n" + "\n".join(
            f"- {said}: {sum(v['conditions'][c] for v in counted)} of {k}" for said, c in zip(met, conditions)))
        finds = [m for m in b.counted_ids if b.models[m]["helped"] > o[RULE]["helped"]]
        calm = [m for m in b.counted_ids if b.models[m]["interrupted"] < o[RULE]["interrupted"]]
        listed = lambda ids, field: ", ".join(f"{NAME[m]}: {b.models[m][field]}" for m in ids)
        q["beside"].append(
            (f"Stuck people found, where it is more than the rule's {o[RULE]['helped']} of {x.stuck}: {listed(finds, 'helped')}." if finds else
             f"No model found more stuck people than the rule, which found {o[RULE]['helped']} of {x.stuck}.") + " " +
            (f"Offers that disturb, where it is fewer than the rule's {o[RULE]['interrupted']}: {listed(calm, 'interrupted')}." if calm else
             f"No model made fewer offers that disturb than the rule, which made {o[RULE]['interrupted']}.") + " These are counts, nothing proven.")
    for m, v in b.models.items():
        if not v["counted"]:
            q["beside"].append(f"**{NAME[m]} is not counted:** {v['why_not']}.")
    bad = {m: b.models[m]["looks_without_answer"] for m in b.counted_ids if b.models[m]["looks_without_answer"]}
    if bad:
        q["beside"].append(f"A look without a valid answer was asked again, three tries in all, and then counts as no offer (more than {EMPTY:.0%} of the looks and a model is not counted). " + " ".join(
            f"{NAME[m]}: {many(c, 'look')}, {many(b.models[m]['visits_touched_by_them'], 'visit')} touched, and the verdict " +
            ("would be the same" if b.models[m]["same_verdict_if_they_were_help"] else "**would change**") + " if they had been offers." for m, c in bad.items()))
    else:
        q["beside"].append("Every counted model gave a valid answer at every look.")
    q["beside"] = "\n\n".join(q["beside"])

    q["onsets"] = f"""## Since when was a person stuck?
"Helped" and "too early" hang on the second from which somebody is stuck. The writer's second is the one that counts. Two blind readers marked every visit too, before any call. Below, the visits where both readers agree with the writer on stuck or fine, {len(b.agreed)} of {x.n}, are counted with each of the four seconds.

{turned if turned else "For every counted model the order against the rule is the same with all four."}

{readers_sentences(b)}

The columns: the writer, the two readers, and the middle of the two readers."""

    free = {m: b.tell(b.own_choice(m)) for m in b.counted_ids}
    q["own"] = f"""## Is it only the threshold that keeps them quiet?
**Counted after the result was known, so it proves nothing and decides nothing.** Here a model offers help at the first look where "help now" is the answer it picked itself, whatever its threshold. {sum(free[m]["right"] < b.models[m]["right"] for m in free)} of the {k} models get fewer visits right that way than with their threshold. They get {between([v["right"] for v in free.values()])}, the clock {o[CLOCK]["right"]}."""

    missing = [m["id"] for m in ALL_MODELS if m["id"] in NOT_FROM_THE_FIRST_ROUND and m["id"] in b.models]
    R = a.readers()
    differ = [(mid, other) for mid in a.models for other in ("clock", "tuned rule") if y.against(R[mid], R[other])["p"] < ALPHA]
    q["sieve"] = f"""## The first round, the sieve
Before the {x.n}, models were asked about {y.n} other visits, with thresholds picked in the same way. The open models of this folder were chosen by licence and by the hosts' terms, not by how they did there.

The {y.n} visits are not fresh: they were used in an earlier test of mine, and I had seen its counts before I fixed how to pick the thresholds. Its numbers decide nothing here."""
    if missing:
        q["sieve"] += f"""

{names(missing)} {"is" if len(missing) == 1 else "are"} not in this table: some of their answers in that round came from a host that does not allow published benchmarks. Their thresholds were picked partly on such answers, which are not here, so for {"this one" if len(missing) == 1 else "these two" if len(missing) == 2 else "these " + str(len(missing))} you have to take the threshold from me."""
    q["sieve"] += "\n\n" + (f"None of the {m1} differs from the clock or from the tuned rule with p under {ALPHA}, even before any correction." if not differ else
                            "With p under 0.05 before any correction: " + ", ".join(f"{NAME[mid]} from the {other}" for mid, other in differ) + ".")

    old_right = y.numbers(y.rule(*a.old_rule))["right"]
    now_right = y.numbers(R["tuned rule"])["right"]
    tied = [pair for pair in a.rule_tied if pair != a.rule]
    q["tuning"] = f"""### Why the rule got {now_right} on the {y.n} here and {old_right} before
An earlier, smaller test of mine got {old_right} on the same {y.n} visits with this rule tuned on {a.earlier.n} practice visits. Here it was tuned on {p.n} others and gets {now_right}. The rule, the {a.rule_tried} pairs tried and the way of picking are the same. Only the practice visits differ: the {a.earlier.n} came from the writer of the {y.n} visits, the {p.n} from another writer. My guess is that this helped the earlier rule."""
    if tied:
        q["tuning"] += f""" The pick is also close: on the {p.n}, {tied[0][0]} seconds or {tied[0][1]} refusals did the same and lost only the tie, and it gets {y.numbers(y.rule(*tied[0]))['right']} on the {y.n}. So the number of a tuned rule depends a lot on the practice visits."""

    q["asked"] = """## What was asked in all
In the first round I counted 23 other models too, closed and open. A few more were asked and not counted, because a host refused the calls or a maker's terms do not allow comparisons. Four closed models were also asked about the 200 visits, so the factor is 13.

None of these is here. I'm not sure that the terms of all their makers and hosts let me publish results."""
    if b.run["left_out"]:
        q["asked"] += f" {'One more open model was asked and is' if b.run['left_out'] == 1 else f'{b.run["left_out"]} more open models were asked and are'} not here, because of the terms of a host."

    q["how"] = f"""## The visits, and what a model was given
Each visit is what one invented person does on one web page for two to four minutes, as the page could see it. There are ten kinds, on five kinds of page (a long form, a checkout, settings, a lesson exercise, a document editor). Stuck people go quiet, try the same thing again and again, search in the wrong places, waver or give up step by step. Fine people get on smoothly, are slow, are away for a while, put mistakes right alone or explore.

- **The {x.n} visits** are new. Two writers who saw nothing of mine wrote them. Two blind readers, who did not get the truth, marked them before any call. All four are language models of the same family as below.
- **The {y.n} visits of the first round** were written by Claude Opus 5.6. Its page is in `how-the-people-were-made/`. Two models of the same family read them without the truth.
- **The {p.n} practice visits**, three of each kind, came from another writer of the same family.

Every ten seconds a model gets everything the page has seen so far, and one question with three answers: help now, wait, not sure. It answers with a chance for each. Below is one look of a practice visit. I asked the hosted versions through OpenRouter. I did not run the weights myself.

**Progress**, for the rule, is an accepted step, a view opened for the first time, a field or choice used for the first time, or 20 or more characters typed or pasted in one go. An accepted step sets the refusals back to zero. **A model's threshold** is the one with the most practice visits right. If several are equally good, the middle one of the longest run of them. **The rule** is the best of {a.rule_tried} pairs on the practice visits, a tie goes to the pair nearest to 30 seconds and 3 refusals. **The clock** is the best of {a.clocks_tried} seconds there, a tie goes to the earlier one. There was little to pick from: saying nothing is right on {p.n - p.stuck} of the {p.n}."""

    T = x.T
    last_stuck = max(t["stuck_from"] for t in T.values() if t["stuck"])
    least_left = min(x.S[i]["end"] - t["stuck_from"] for i, t in T.items() if t["stuck"])
    first_end = min(x.S[i]["end"] for i, t in T.items() if not t["stuck"])
    strict = sum(v["threshold"] >= .9 for v in counted)
    unversioned = [m for m in b.models if not re.search(r"-\d{8}$", b.info[m]["version"])]
    limits = [
        f"**Nothing about real people.** One family of models wrote and marked the visits. A model may find their people easier to read than life, or harder.",
        f"**Stuck people are {x.stuck} of the {x.n}.** On a real page it is far fewer, and then every interruption weighs more.",
        f"**{p.n} visits gave the thresholds.** {strict} of the {k} counted models got a threshold of 0.9 or higher. A high threshold makes a model quiet, so how little most of them speak is partly my doing. A larger practice set could give another order.",
        f"**The length of a visit gives something away.** Everybody who is stuck is stuck by second {last_stuck} and stays at least {least_left} seconds more, while a fine visit may end from second {first_end} on. A clock can use that. On a real page it could not.",
        f"**{x.n} visits can't show a small lead.** With the factor {b.times}, a model needs a lead of {smallest_lead(40, b.times)} visits if 40 are judged differently from the rule, and of {smallest_lead(60, b.times)} if 60 are.",
        "**The test takes the visits as independent.** A second question, about a closed model, was asked on the same visits. The error of 0.05 is claimed for the question here alone.",
        "**A hosted model can change,** and another host can answer differently." + (f" {names(unversioned)} {'carries' if len(unversioned) == 1 else 'carry'} no version in the name, so a silent change can't be seen there." if unversioned else ""),
        "**One thing was changed after the first call.** The program that asks counted refusals of calls that were sent together as refusals in a row, and ended a model without waiting once, against the plan. It was repaired before any answer had been opened or counted. The text of the plan and the program that counts did not change.",
    ]
    q["limits"] = "## What this can't show\n" + "\n".join(f"{i}. {t}" for i, t in enumerate(limits, 1))

    log = [c for c in rows(ROOT / "data" / "round2-attempts.jsonl") if c["model"] in b.models]
    refused, cut = sum(c["http"] == 429 for c in log), sum(c["http"] is None for c in log)
    q["cost"] = f"""## What the run cost, and how to run it again
Asking these {n} models about the {x.n} visits, {x.looks} looks each, took {len(log)} calls and cost {sum(c['cost'] for c in log):.2f} USD."""
    if refused:
        q["cost"] += f" {many(refused, 'call was', 'calls were')} refused by a host and asked again later{'' if all(len(b.rows[m]) == x.looks for m in b.models) else ' or not at all'}."
    if cut:
        q["cost"] += f" {many(cut, 'call was', 'calls were')} cut off without an answer and {'is' if cut == 1 else 'are'} counted at the highest possible price."
    q["cost"] += " Calls to closed models are not in these numbers, nor one trial look with each model before the run."

    q["again"] = """### Ask the models again
It is switched off, because it costs money. Put your OpenRouter key into the environment variable `OPENROUTER_API_KEY`, then set `ASK = True` and a limit you are happy with. The key is not written anywhere. New answers go to `answers-new/`, the saved ones are not touched. Each call names the host that served the study and allows no other. For a fair count, ask the practice visits too and pick the threshold again. This part was not run for the study."""

    table = ["| Model | Licence of the weights | Served by | Saved calls | Read on |", "|---|---|---|---|---|"]
    used = []
    for d in ALL_MODELS:
        if d["id"] not in b.models:
            continue
        calls = len(b.rows[d["id"]])
        if d["id"] in a.models:
            calls += y.looks + p.looks + same_twice(y, d["id"])[1]
        extra = f" ({d['note']})" if d.get("note") else ""
        table.append(f"| {d['name']} ({d['maker']}) | [{d['licence']}](https://huggingface.co/{d['weights']}){extra} | [{d['host']}]({HOSTS[d['host']][0]}) | {calls} | {READ_ON} |")
        used += [] if d["host"] in used else [d["host"]]
    said = ["| Whose words | Text | What it says on comparing and publishing | Read on |", "|---|---|---|---|"]
    said += [f"| {h}, a host | [{HOSTS[h][1]}]({HOSTS[h][0]}) | {HOSTS[h][2]} | {READ_ON} |" for h in used]
    said += [f"| {key} | [{v[1]}]({v[0]}) | {v[2]} | {READ_ON} |" for key, v in OTHERS.items()]
    q["terms"] = f"""## Licences and terms
This is my own reading, not legal advice. In this folder each model has one host. In the {x.n} visits every call named it and allowed no other, and it is saved with every answer. For the first round I looked the host of each call up in OpenRouter's own record. Those records are not in this folder.

{chr(10).join(table)}

{chr(10).join(said)}

Cloudflare asks that whoever publishes a benchmark gives all that is needed to repeat it. That is what this folder is for: the visits, the question, the program, the thresholds, the hosts and every answer on the {x.n} visits.{f" For {names(missing)} the practice answers are missing, so their thresholds have to be taken from me, or picked again with the last part of this notebook." if missing else ""}"""
    return q


def readme_line(a, b):
    return f"**{warning(a, b)}** It says nothing about real people."


def book():
    return json.loads((ROOT / "study.ipynb").read_text(encoding="utf-8"))


def source(cell):
    return "".join(cell["source"])


def check(a, b):
    """Stops when a count differs from the first count, or a text cell differs from what is counted now."""
    bad = same_as_before(a) + b.differences()
    if bad:
        raise SystemExit("These counts differ from the first count:\n" + "\n".join(bad[:30]))
    want, have = cells(a, b), {c["id"]: source(c) for c in book()["cells"] if c["cell_type"] == "markdown"}
    wrong = sorted(key for key in set(want) | set(have) if want.get(key) != have.get(key))
    if wrong:
        raise SystemExit(f"The text of these cells differs from the count: {', '.join(wrong)}. Run: python program/words.py")
    if readme_line(a, b) not in (ROOT / "README.md").read_text(encoding="utf-8"):
        raise SystemExit("The README does not say how many visits there are.")
    return f"All counts equal the first count, and all {len(want)} text cells agree with them."


if __name__ == "__main__":
    a, b = both()
    nb, q = book(), cells(a, b)
    assert sorted(q) == sorted(c["id"] for c in nb["cells"] if c["cell_type"] == "markdown")
    for c in nb["cells"]:
        if c["cell_type"] == "markdown":
            c["source"] = q[c["id"]]
    (ROOT / "study.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    readme, found = re.subn(r"(?m)^\*\*All visits and people are invented:.*$", lambda _: readme_line(a, b), readme)
    assert found == 1
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    print("written")
