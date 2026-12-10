"""Compare refund queue policies on synthetic shifts."""

import argparse
import random
from dataclasses import dataclass


POLICIES = ("oldest-first", "highest-risk-first")


@dataclass(frozen=True)
class Claim:
    arrival: int
    deadline: int
    review_minutes: int
    risk: float
    is_abuse: bool


@dataclass(frozen=True)
class Outcome:
    abuse_caught: int
    abuse_total: int
    missed_deadlines: int
    legitimate_wait_minutes: int
    legitimate_completed: int


def generate_shift(seed):
    rng = random.Random(seed)
    claims = []
    for _ in range(100):
        arrival = rng.randrange(360)
        risk = rng.betavariate(1, 4)
        claims.append(Claim(
            arrival=arrival,
            deadline=arrival + rng.randint(15, 120),
            review_minutes=rng.randint(2, 8),
            risk=risk,
            is_abuse=rng.random() < risk,
        ))
    return sorted(claims, key=lambda claim: claim.arrival)


def replay_shift(claims, policy):
    pending = []
    next_claim = 0
    minute = 0
    abuse_caught = completed = legitimate_wait = legitimate_completed = 0

    while minute < 480:
        while next_claim < len(claims) and claims[next_claim].arrival <= minute:
            pending.append(claims[next_claim])
            next_claim += 1

        pending = [claim for claim in pending if claim.deadline > minute]
        if not pending:
            if next_claim == len(claims):
                break
            minute = claims[next_claim].arrival
            continue

        if policy == "oldest-first":
            chosen_index = 0
        elif policy == "highest-risk-first":
            chosen_index = max(
                range(len(pending)),
                key=lambda index: pending[index].risk,
            )
        else:
            raise ValueError(f"Unknown policy: {policy}")

        claim = pending.pop(chosen_index)

        started = minute
        minute += claim.review_minutes
        if minute <= min(claim.deadline, 480):
            completed += 1
            if claim.is_abuse:
                abuse_caught += 1
            else:
                legitimate_completed += 1
                legitimate_wait += started - claim.arrival

    return Outcome(
        abuse_caught=abuse_caught,
        abuse_total=sum(claim.is_abuse for claim in claims),
        missed_deadlines=len(claims) - completed,
        legitimate_wait_minutes=legitimate_wait,
        legitimate_completed=legitimate_completed,
    )


def benchmark_shift(seed):
    claims = generate_shift(seed)
    return tuple(replay_shift(claims, policy) for policy in POLICIES)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--shifts", type=int, default=1000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if args.shifts < 1:
        parser.error("--shifts must be positive")

    seeds = range(args.seed, args.seed + args.shifts)
    results = [benchmark_shift(seed) for seed in seeds]

    for index, policy in enumerate(POLICIES):
        outcomes = [shift[index] for shift in results]
        caught = sum(outcome.abuse_caught for outcome in outcomes)
        total_abuse = sum(outcome.abuse_total for outcome in outcomes)
        missed = sum(outcome.missed_deadlines for outcome in outcomes)
        wait = sum(outcome.legitimate_wait_minutes for outcome in outcomes)
        legitimate_completed = sum(outcome.legitimate_completed for outcome in outcomes)
        print(f"{policy}: caught {caught}/{total_abuse} abuse cases on time")
        legitimate_missed = missed - (total_abuse - caught)
        print(f"  Missed deadlines: {missed} total, {legitimate_missed} legitimate")
        if legitimate_completed:
            print(f"  Mean wait for on-time legitimate reviews: {wait / legitimate_completed:.1f} min")


if __name__ == "__main__":
    main()
