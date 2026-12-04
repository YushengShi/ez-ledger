import csv
from pathlib import Path

from sklearn.linear_model import LogisticRegression

from evaluate_baseline import risk_score

def features(claim):
    return [
        int(claim["prior_claims_on_payment"]),
        int(claim["merchant_outage"]),
    ]

def report(name, ranked_claims, review_limit, total_abuse):
    reviewed = ranked_claims[:review_limit]
    abuse_found = sum(int(claim["is_abuse"]) for claim in reviewed)
    legitimate_reviewed = len(reviewed) - abuse_found

    print(
        f"{name}: caught {abuse_found}/{total_abuse} abuse cases, "
        f"reviewed {legitimate_reviewed} legitimate cases"
    )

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
    # see what the model learned
    print("Prior claims weight:", model.coef_[0][0])
    print("Merchant outage weight:", model.coef_[0][1])

    probabilities = model.predict_proba([features(claim) for claim in test_claims])
    abuse_column = list(model.classes_).index(1)
    scored_claims = zip(test_claims, probabilities[:, abuse_column])
    ranked_pairs = sorted(scored_claims, key=lambda pair: pair[1], reverse=True)
    model_ranked = [claim for claim, score in ranked_pairs]

    print(f"Training claims: {len(train_claims)}")
    print(f"Held-out claims: {len(test_claims)}")
    
    rule_ranked = sorted(test_claims, key=risk_score, reverse=True)
    total_abuse = sum(int(claim["is_abuse"]) for claim in test_claims)

    for review_limit in (5, 10, 20):
        print(f"\nReview budget: {review_limit}")
        report("Oldest first", test_claims, review_limit, total_abuse)
        report("Handwritten rule", rule_ranked, review_limit, total_abuse)
        report("Logistic regression", model_ranked, review_limit, total_abuse)

if __name__ == "__main__":
    main()