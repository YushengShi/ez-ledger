# ez-ledger
A Python fintech sandbox for simulated payments, refund requests, and fraud investigations using machine learning and an AI assistant.

## Refund review simulation benchmark

Compare oldest-first and highest-risk-first scheduling on the same seeded,
synthetic refund-review shifts. Each shift models one reviewer, claim arrivals,
review durations, and deadlines. The benchmark reports abuse cases caught on
time, missed deadlines, and mean wait among legitimate claims completed on time.
It also checks that serial and parallel replay produce identical outcomes and
measures wall-clock speedup, including worker startup.

Run from the repo root with Python. The benchmark uses the standard library and
runs independently of Django, the database, and external APIs.

```bash
python experiments/refund_review/benchmark.py --shifts 5000 --workers 4
```

The benchmark adapts the parallel simulation methodology in [JaxMARL-HFT
(Mohl et al., 2025)](https://arxiv.org/abs/2511.02136v1) to refund review.
Results describe this synthetic queue and CPU replay setup. The two fixed
policies serve as baselines for a future learned scheduler.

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
