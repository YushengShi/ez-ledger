# ez-ledger
A Python fintech sandbox for simulated payments, refund requests, and fraud investigations using machine learning and an AI assistant.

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
