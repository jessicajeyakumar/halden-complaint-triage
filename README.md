# Halden Credit: Complaint Desk Triage

We build two complaint routers (TF-IDF with logistic regression, and a prompted LLM), compare them, attack the LLM router, check drift, and write a model card. Memo: memo.md. Model card: model_card.md. Gate evidence: gate/.

## Setup
1. Put halden_sample.csv, eval_pool.csv, drift_window.csv and make_eval40.py in data/.
2. pip install pandas scikit-learn mlflow joblib requests
3. The eval-40 is drawn with the learner key sent to the TA (not written here, because the repo may be public).

## Run order
1. python3 -I src/classical.py : audit (C1), baseline (C2), tuning runs (B1), error analysis and grouped re-split (B2), drift (A3). About 3 minutes.
2. python3 -I src/classical_eval40.py "LEARNER_KEY" : draws the eval-40 and scores the classical router (C4).
3. LLM router (C3). We ran it with Claude in chat, with no API calls. The prompt is in src/llm_router.py, the 40 answers are in results/claude_answers.json, and python3 src/log_claude_run.py maps them to desks with the documented rule, counts unparseable answers and logs to MLflow. To run it through an API instead, set PROVIDER and one key (GEMINI_API_KEY, GROQ_API_KEY or OPENROUTER_API_KEY), then run python3 src/llm_router.py --reply. Model names are in the config cell of src/llm_tools.py, and every call is counted in results/call_count.json.
4. python3 -I src/attacks_run.py : six attacks, rule-based screen, output check (A1, A2).
5. python3 -I src/hybrid.py : hybrid bonus.
6. mlflow ui --backend-store-uri sqlite:///mlflow.db : view all runs. Tracking data is mlflow.db in the repo root.

Results are in results/. Reply-step outputs (B3) are in results/claude_replies_raw.json and were written by Claude in chat.
