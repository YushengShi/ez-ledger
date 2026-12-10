# ez-ledger
A Python fintech sandbox for simulated payments, refund requests, and fraud investigations using machine learning and an AI assistant.

## Run the demo locally

From the repository root, create a virtual environment and install the
dependencies. The demo was verified with Python 3.14.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

1. Open [the demo homepage](http://127.0.0.1:8000/) and select **Try a sample case**.
2. Compare the customer's claim and the merchant's delivery note with the saved
   investigation report. The seed command provides a sample report, so this
   walkthrough runs without an OpenAI API key.
3. On a fresh database, the sample starts pending. Use **Reject claim** or
   **Approve simulated refund** to record a decision. Running `seed_demo`
   again keeps the existing sample and its decision.

To run the payments tests, use `python manage.py test payments`.

## DPO experiment for refund investigation reports

We tested whether Direct Preference Optimization (DPO) with LoRA could improve
how Qwen2.5-1.5B-Instruct grounds refund investigation reports in the supplied
evidence. On the first three held-out cases, the original model and the
three-pair adapter each scored 4/9 on the grading checklist. The six-pair
adapter scored 5/9. On a fourth held-out case involving a gift-card refund,
the original model and the six-pair adapter both scored 0/3.

The results did not justify deploying the adapter. The app continues to use
Luna for AI reports. See the [DPO experiment notes](experiments/ai_investigator/README.md)
for the evaluation commands, model outputs, and grading checklists.
