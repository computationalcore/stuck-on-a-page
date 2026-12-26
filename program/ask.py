"""Asks the models again, with your own key and your own money. One call after the other.
The key is read from the environment variable OPENROUTER_API_KEY, never written and never printed.
Stops at your limit, at a refusal of the host, and when a look gets no answer twice. Only answers are saved, to answers-new/.
Run it again and it goes on where it stopped.
Each call names one host and allows no other, and the host that answered is saved."""
import http.client, json, os, time, urllib.error, urllib.request

from visits import ROOT, as_list, load, looks, question, rows

URL = "https://openrouter.ai/api/v1/decisions"


def body(model, visit, second, host):
    """What is sent for one look: the same words and the same question as in the study, and the host that may answer."""
    return {"model": model, "state": as_list(visit, second), "questions": {"next": question()}, "provider": {"only": [host], "allow_fallbacks": False}}


def cost(model, where="round2"):
    """What one full run should cost, from the saved answers, or None if there are none. Prices can have changed since."""
    path = ROOT / "answers" / where / f"{model.replace('/', '--')}.jsonl"
    return sum(r["cost"] or 0 for r in rows(path)) if path.exists() else None


def ask(model, where, limit_usd, host, url=URL):
    """where: "round2", "visits" or "practice". host: the name OpenRouter has for it, as in data/round2-run.json."""
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise SystemExit("Set the environment variable OPENROUTER_API_KEY first.")
    visits, _ = load(where)
    folder = ROOT / "answers-new" / where
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{model.replace('/', '--')}.jsonl"
    spent = sum(r["cost"] or 0 for f in (ROOT / "answers-new").rglob("*.jsonl") for r in rows(f))
    done = {(r["id"], r["t"]) for r in rows(path)} if path.exists() else set()
    with path.open("a", encoding="utf-8") as out:
        for i, v in visits.items():
            for t in looks(v):
                if (i, t) in done:
                    continue
                if spent >= limit_usd:
                    return f"stopped at your limit, {spent:.4f} USD spent"
                data = json.dumps(body(model, v, t, host)).encode()
                for attempt in (1, 2):
                    if attempt == 2:
                        time.sleep(2)
                    try:
                        call = urllib.request.Request(url, data, {"Authorization": "Bearer " + key, "Content-Type": "application/json"})
                        with urllib.request.urlopen(call, timeout=30) as res:
                            got = json.load(res)
                        break
                    except urllib.error.HTTPError as err:
                        if err.code < 500:
                            return f"stopped, the host answered {err.code}. {spent:.4f} USD spent"
                        got = {}
                    except (OSError, ValueError, http.client.HTTPException):
                        got = {}
                a, use = got.get("answers") or {}, got.get("usage") or {}
                spent += use.get("cost") or 0
                answer = a.get("next") or {}
                if not answer.get("choice") or "help_now" not in (answer.get("probabilities") or {}):
                    return f"stopped, no answer for visit {i} at second {t}. Nothing was saved for it. Run it again to go on. {spent:.4f} USD spent"
                out.write(json.dumps({"id": i, "t": t, "choice": answer["choice"], "p": answer["probabilities"],
                                      "tokens": use.get("input_tokens"), "cost": use.get("cost"), "model": got.get("model"), "host": got.get("provider")}) + "\n")
                out.flush()
    return f"complete, {spent:.4f} USD spent"
