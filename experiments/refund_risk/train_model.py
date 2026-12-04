import csv
from pathlib import Path

from sklearn.linear_model import LogisticRegression

from evaluate_baseline import risk_score

def features(claim):
    return [
        int(claim["prior_claims_on_payment"]),
        int(claim["merchant_outage"]),
    ]

def report(name, ranked_claims):
    reviewed = ranked_claims[:10]
    abuse_found = sum(int(claim["is_abuse"]) for claim in reviewed)
    print(f"{name}: {abuse_found} abuse cases in {len(reviewed)} reviews")

def main():
    csv_path = Path(__file__).with_name("synthetic_claims.csv")
    with csv_path.open(newline="", encoding="utf-8") as csv_file:
        claims = list(csv.DictReader(csv_file))

    claims.sort(key=lambda claim: claim["submitted_at"])
    split = int(len(claims) * .8)
    train_claims = claims[:split]
    test_claims = claims[split:]

    model = LogisticRegression()
    model.fit(
        [features(claim) for claim in train_claims],
        [int(claim["is_abuse"]) for claim in train_claims],
    )

    probabilities = model.predict_proba([features(claim) for claim in test_claims])
    abuse_column = list(model.classes_).index(1)
    scored_claims = zip(test_claims, probabilities[:, abuse_column])
    ranked_pairs = sorted(scored_claims, key=lambda pair: pair[1], reverse=True)
    model_ranked = [claim for claim, score in ranked_pairs]

    print(f"Training claims: {len(train_claims)}")
    print(f"Held-out claims: {len(test_claims)}")
    report("Oldest first", test_claims)
    report("Handwritten rule", sorted(test_claims, key=risk_score, reverse=True))
    report("Logistic regression", model_ranked)

if __name__ == "__main__":
    main()