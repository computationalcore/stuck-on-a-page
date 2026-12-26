# Can an open model tell when someone is stuck on a web page?

A study by Vin Busquet, December 2026.

[![The demo: a drawn web page, and under it the list of actions a model reads](assets/demo.png)](https://computationalcore.github.io/stuck-on-a-page/demo/)

| | Open | What you can do |
| --- | --- | --- |
| **Demo** | [Open](https://computationalcore.github.io/stuck-on-a-page/demo/) | Watch a visit, offer help when you think the person is stuck, and compare yourself with the models. The log shows what a model reads |
| **Notebook** | [Open](https://github.com/computationalcore/stuck-on-a-page/blob/main/study.ipynb) | Read the answer, the numbers and what they can't show |
| **Notebook in Colab** | [Open](https://colab.research.google.com/github/computationalcore/stuck-on-a-page/blob/main/study.ipynb) | Run it in the browser, without installing anything and without a key |

**All visits and people are invented: 200 visits for the main count, 100 for the first round and 30 practice visits.** It says nothing about real people.

The notebook `study.ipynb` holds the answer, the numbers and what they can't show. It counts them from the saved answers in `answers/`, so you get the same ones without a key and without paying anything. It stops if a count differs from the first count, or if its text differs from what it counts.

I asked other models too, closed and open. They are not in this folder, the notebook says why.

AI agents helped to write the program, run the calls and draft this text.

## Run it on your computer
Tested with Python 3.13.
```
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/jupyter nbconvert --to notebook --execute --inplace study.ipynb
```
Then open `study.ipynb` in a notebook viewer you have, such as JupyterLab or VS Code. The steps above install none. The counting takes a few minutes at most. On Windows the folder is `.venv\Scripts\` instead of `.venv/bin/`.

## Leave a model out
Put its id into `LEAVE_OUT` in `program/settings.py`, run `.venv/bin/python program/words.py`, and execute the notebook again. Tables, chart and text follow. Its saved answers stay in `answers/` until you delete them.

## Ask the models again
The last part of the notebook does it with your own OpenRouter key. It is switched off, because it costs money. It saves only real answers, and stops at your limit, at a refusal of the host, and when a look gets no answer twice. Hosts change their models, so your answers can differ from mine.

## What is in here
| Folder or file | What it holds |
|---|---|
| `data/round2.jsonl`, `data/round2-readers.jsonl` | the invented visits of the main count, with the truth, and the marks of two blind readers |
| `data/round2-run.json` | the models of the main count, their versions, hosts and thresholds |
| `data/round2-attempts.jsonl` | every call of the main count, with what it cost |
| `data/round2-counted.json` | what the program that ran the round counted, to compare with |
| `answers/round2/` | every saved answer of the main count, without request numbers and times |
| `data/visits.jsonl` | the 100 invented visits of the first round, with the truth |
| `data/practice.jsonl` | 30 invented visits on which thresholds, rule and clock were picked |
| `data/earlier-practice.jsonl` | 10 practice visits of an earlier test, only to count its rule again |
| `data/readers.jsonl` | the marks of two blind readers of the first round: `stuck`, and `from`, the second from which they would offer help |
| `data/counted-before.json` | what the first program counted in the first round, to compare with |
| `answers/visits/`, `answers/practice/` | every answer of 7 of the models in the first round, with its price. Who served them: see the notebook, "Licences and terms" |
| `answers/twice/` | ten looks of each of these 7, asked a second time |
| `how-the-people-were-made/` | the page the writer of the 100 visits of the first round got |
| `questions.json` | the question, word for word |
| `program/` | the visits, the counting, the chart, the text, and the part that asks again |
| `demo/index.html` | the demo, one page that works without a network. Four of the reasons it shows are corrected, the data are not changed |

All people, pages and shops are invented.

## License and terms
See `LICENSE`. The terms of the models and hosts are listed in the notebook.
