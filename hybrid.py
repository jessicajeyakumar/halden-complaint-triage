"""Bonus: send a complaint to the LLM only when the classical router is unsure. Uses Claude's eval-40 answers."""
import json, joblib, numpy as np, pandas as pd
e = pd.read_csv("data/eval40.csv"); llm = np.array(json.load(open("results/claude_answers.json")))
m = joblib.load("results/classical_winner.joblib"); P = m.predict_proba(e.narrative); cls = m.classes_[P.argmax(1)]; conf = P.max(1)
rows = []
for t in [0, .4, .5, .6, .7, .8, 1.01]:
    use = conf < t; pred = np.where(use, llm, cls)
    rows.append(dict(threshold=t, llm_calls=int(use.sum()), calls_saved_pct=round(100*(1-use.mean()),1), accuracy=round(float((pred == e.desk).mean()),3)))
h = pd.DataFrame(rows); h.to_csv("results/hybrid.csv", index=False); print(h.to_string(index=False))
print("classical wrong & confident>=0.7:", int(((cls != e.desk) & (conf >= .7)).sum()), "of", int((cls != e.desk).sum()))
