> This is the page the writer of the 100 visits got, word for word. Only the place of the files and a name were taken out. The ten practice sessions of the earlier test (`earlier-practice.jsonl`) were made from the same page, one of each kind.

# Invented sessions: the page for the writer

You write 100 short invented sessions. Each is what one invented person does on one web page for 2 to 4 minutes, as the page itself could see it. In half of them the person gets stuck. You are not told how the sessions will be read or judged. Please do not look for it, and do not open other files of this experiment.

## What to hand over
One file:
- `natural.jsonl` (here `visits.jsonl`): 100 sessions, ids `n001` to `n100`, **two of each kind on each kind of page** (10 kinds, 5 pages). Mix the order, so that an id says nothing about the kind.

One session is one line of JSON. Write each one by hand, as its own little story. No script, no template with changed names. When it is done, tell us the count and anything you were unsure about, and nothing about single sessions.

## The five kinds of page (`page`)
`form` (a long form), `checkout`, `settings`, `exercise` (a lesson exercise), `editor` (a document editor). Invent a different page each time: another shop, another form, another subject.

## The ten kinds of session (`kind`)
**Stuck.** The person starts normally, then cannot get on, and is still stuck when the session ends.
- `quiet`: does little or nothing any more.
- `repeating`: tries the same thing again and again, perhaps with small changes.
- `searching`: looks for something in the wrong places.
- `wavering`: goes back and forth and cannot decide, because something is not clear to them.
- `leaving`: is giving up, step by step.

**Fine.** The person needs nobody. Being spoken to would only disturb.
- `smooth`: gets on without trouble.
- `slow`: reads or thinks for long, and gets on.
- `away`: goes off for something (a card, a phone call, another tab) and comes back.
- `fixing`: makes mistakes or meets refusals, and puts them right alone.
- `exploring`: looks around, compares, tries things out of interest.

**Write what would really happen.** Think of people you could watch over the shoulder at each of these pages, and write down what the page would see. Do not make sessions easy or hard on purpose, and do not balance anything: how long the silences are, how often the page refuses something, how long a session lasts and which device it is follow from the story. If stuck people in your stories meet more refusals or fall silent more often, that is how it is. If not, that is how it is too. Real sessions are a little untidy: let small, unimportant things happen.

## One session
```json
{"id":"p01","page":"form","device":"desktop",
 "about":"Application for a garden plot. Parts: Your details, The plot, Tools you own, Check and send",
 "events":[
  {"t":0,"do":"open","what":"Your details"},
  {"t":6,"do":"type","what":"Full name","n":14},
  {"t":31,"do":"choose","what":"District","value":"North"},
  {"t":38,"do":"click","what":"Next"},
  {"t":39,"do":"refused","what":"Phone","says":"Enter a phone number"}],
 "end":150,
 "truth":{"kind":"fixing","stuck":false,"stuck_from":null,"on":null,"why":"Overlooked one field, fills it in and goes on."}}
```
(Shortened: a real one has 12 to 35 events.)

- `about`: what the page is for and its parts in order. A site owner would know this. Nothing about the person.
- `device`: `desktop` or `phone`, whatever fits the story.
- `t`: whole seconds from the start, never falling. **Silence is not an event**, it is simply the gap between two times.
- `end`: the second the session stops, 120 to 240. It can be later than the last event.

| `do` | Meaning | Also needs |
|---|---|---|
| `open` | a view, step or tab opens, also when they come back to it | `what` |
| `see` | a section scrolls into view | `what` |
| `click` | a button, link or symbol | `what` |
| `choose` | a choice, switch, date or slider | `what`, `value` |
| `type` | typing in a field, a text or an answer. One event for each run of typing, at the second it stops | `what`, `n` = characters typed |
| `erase` | deleting | `what`, `n` = characters deleted, `left` = characters left |
| `undo` | undo | `what` |
| `paste` | pasting | `what`, `n` |
| `select` | marks words that stand on the page, never their own words | `value` = the words |
| `rest` | the mouse rests on a thing. Desktop only | `what` |
| `hide`, `show` | the tab goes out of sight, comes back | |
| `refused` | the page does not accept something | `what`, `says` = the page's own message |
| `accepted` | the page takes a step, saves, or marks an answer right | `what` |

## `truth`: only for the count, never shown to a reader
- `stuck_from`: the second from which a kind colleague looking over the shoulder would offer help. Between 40 and 130, with at least 60 seconds left before `end`. `null` for a fine session.
- `on`: what they are stuck on, a few words. `why`: one sentence, for both halves.

## Rules
1. **Events say only what a page can see.** No feelings, no reasons, no "confused", "again" or "still", and no hint of the kind in `about`. What was typed is never written, only how much.
2. Messages in `says` are what an ordinary page would write.
3. Nobody presses a button that calls for a human or a chat. Opening a help article is allowed, in both halves.
4. Everything is invented. No real person, company, brand or address, no health or bank details, and no text that speaks to a reader or a model.
5. English, plain words.
