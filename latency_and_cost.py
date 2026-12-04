
import json
import sys
from pathlib import Path
from statistics import mean, median

folder = Path(sys.argv[1] if len(sys.argv) > 1 else "responses")
TOKEN_KEYS = ("prompt_tokens", "completion_tokens", "total_tokens")

def find_value(data, key):
    if isinstance(data, dict):
        if key in data:
            return data[key]
        data = list(data.values())
    if isinstance(data, list):
        for item in data:
            value = find_value(item, key)
            if value is not None:
                return value
    return None

for f in ("context", "generation"):
    keys = ("latency_s",)
    if f == "generation":
        keys += TOKEN_KEYS
    values = {key: [] for key in keys}

    for path in sorted(folder.glob(f"*_{f}.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for key in keys:
            value = find_value(data, key)
            if value is None:
                print(f"Warning: no {key} in {path.name}")
            else:
                values[key].append(value)

    print(f"\n{f}:")
    for key, numbers in values.items():
        if not numbers:
            print(f"  {key}: no values found in '{folder}'")
        elif key == "latency_s":
            print(f"  {key}:")
            print(f"    mean = {mean(numbers):.3f} s")
            print(f"    median = {median(numbers):.3f} s")
            print(f"    min = {min(numbers):.3f} s")
            print(f"    max = {max(numbers):.3f} s")
        else:
            print(f"  {key}: mean = {mean(numbers):.1f}")
