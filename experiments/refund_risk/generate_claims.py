import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

def main():
    rng = random.Random(42) # seed
    start = datetime(2026,1,1,9)
    output_path = Path(__file__).with_name("synthetic_claims.csv")
    abuse_count = 0

    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow([
            "claim_id",
            "submitted_at",
            "prior_claims_on_payment",
            "merchant_outage",
            "is_abuse",
        ])

        for claim_id in range(1,1001):
            submitted_at = start + timedelta(minutes= 30 * (claim_id - 1))
            prior_claims = rng.choices([0, 1, 2, 3], weights=[70, 20, 8, 2])[0]
            merchant_outage = int(rng.random() < 0.15)

            abuse_probability = .03 + .08 * prior_claims
            if merchant_outage:
                abuse_probability *= .25

            is_abuse = int(rng.random() < abuse_probability)
            abuse_count += is_abuse

            writer.writerow([
                claim_id,
                submitted_at.isoformat(),
                prior_claims,
                merchant_outage,
                is_abuse,
            ])

    print(f"Wrote 1,000 claims, including {abuse_count} labeled abuse cases.")

if __name__ == "__main__":
    main()