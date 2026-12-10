import json
from pathlib import Path

def load_preferences(path):
    pairs = []

    with path.open(encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            pair = json.loads(line)

            for field in ("prompt", "chosen", "rejected"):
                value = pair.get(field)
                if not isinstance(value, str) or not value.strip():
                    raise ValueError(f"Line {line_number}: {field} must be nonempty text.")

            if pair["chosen"].strip() == pair["rejected"].strip():
                raise ValueError(f"Line {line_number}: the two reports are identical.")

            pairs.append(pair)
    return pairs


if __name__ == "__main__":
    path = Path(__file__).with_name("preferences.jsonl")
    pairs = load_preferences(path)
    print(f"Loaded {len(pairs)} preference pairs.")