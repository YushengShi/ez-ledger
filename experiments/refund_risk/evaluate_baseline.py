import csv
from pathlib import Path

def risk_score(claim):
    if claim["merchant_outage"] == "1":
        return 0
    return int(claim["prior_claims_on_payment"])

def main():
    csv_path = Path(__file__).with_name("sample_claims.csv")

    with csv_path.open(newline="", encoding="utf-8") as csv_file:
        claims = list(csv.DictReader(csv_file))

    oldest_first = sorted(claims, key=lambda claim: claim["submitted_at"])
    reviewed_claims = oldest_first[:3]

    reviewed_ids = [claim["claim_id"] for claim in reviewed_claims]
    abuse_found = sum(int(claim["is_abuse"]) for claim in reviewed_claims)

    print("Reviewed claim IDs:", ", ".join(reviewed_ids))
    print(f"Abuse cases found: {abuse_found} out of {len(reviewed_claims)} reviewed claims")

    ranked_by_risk = sorted(oldest_first, key=risk_score, reverse=True)
    risk_reviewed = ranked_by_risk[:3]
    risk_ids = [claim["claim_id"] for claim in risk_reviewed]
    risk_abuse_found = sum(int(claim["is_abuse"]) for claim in risk_reviewed)

    print("Risk-ranked claim IDs: ", ", ".join(risk_ids))
    print(f"Abuse cases found by rule: {risk_abuse_found} out of {len(risk_reviewed)} reviewed claims")

if __name__ == "__main__":
    main()