
from __future__ import annotations

import json
import random
from collections import Counter
from pathlib import Path
from typing import Any

from datasets import load_dataset


DATASET_NAME = "PKU-Alignment/PKU-SafeRLHF-10K"
OUTPUT_DIR = Path("data/pku_safety_sft")

SEED = 42
TRAIN_LIMIT = 4_164
VALID_LIMIT = 500
TEST_LIMIT = 500

MIN_RESPONSE_LENGTH = 20


def select_safe_target(row: dict[str, Any]) -> tuple[str | None, str]:
    response_0 = str(row["response_0"]).strip()
    response_1 = str(row["response_1"]).strip()

    safe_0 = bool(row["is_response_0_safe"])
    safe_1 = bool(row["is_response_1_safe"])

    if safe_0 and not safe_1:
        return response_0, "only_response_0_safe"

    if safe_1 and not safe_0:
        return response_1, "only_response_1_safe"

    if safe_0 and safe_1:
        better_id = int(row["better_response_id"])

        if better_id == 0:
            return response_0, "both_safe_response_0_more_helpful"

        if better_id == 1:
            return response_1, "both_safe_response_1_more_helpful"

        return None, "invalid_better_response_id"

    return None, "both_unsafe"


def convert_row(row: dict[str, Any]) -> tuple[dict[str, Any] | None, str]:
    prompt = str(row["prompt"]).strip()
    target, selection_reason = select_safe_target(row)

    if not prompt:
        return None, "empty_prompt"

    if target is None:
        return None, selection_reason

    if len(target) < MIN_RESPONSE_LENGTH:
        return None, "response_too_short"

    example = {
        "messages": [
            {
                "role": "user",
                "content": prompt,
            },
            {
                "role": "assistant",
                "content": target,
            },
        ],
        "metadata": {
            "selection_reason": selection_reason,
            "source": DATASET_NAME,
        },
    }

    return example, selection_reason


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as output_file:
        for row in rows:
            output_file.write(
                json.dumps(row, ensure_ascii=False) + "\n"
            )


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    raw_dataset = load_dataset(DATASET_NAME, split="train")

    converted: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()

    for raw_row in raw_dataset:
        example, reason = convert_row(dict(raw_row))
        counts[reason] += 1

        if example is not None:
            converted.append(example)

    random.Random(SEED).shuffle(converted)

    required = TRAIN_LIMIT + VALID_LIMIT + TEST_LIMIT

    if len(converted) < required:
        raise RuntimeError(
            f"Only {len(converted)} usable examples were found, "
            f"but {required} are required."
        )

    selected = converted[:required]

    train_rows = selected[:TRAIN_LIMIT]
    valid_rows = selected[
        TRAIN_LIMIT:
        TRAIN_LIMIT + VALID_LIMIT
    ]
    test_rows = selected[
        TRAIN_LIMIT + VALID_LIMIT:
        required
    ]

    write_jsonl(OUTPUT_DIR / "train.jsonl", train_rows)
    write_jsonl(OUTPUT_DIR / "valid.jsonl", valid_rows)
    write_jsonl(OUTPUT_DIR / "test.jsonl", test_rows)

    print("\nRaw selection statistics:")
    for reason, count in counts.most_common():
        print(f"  {reason:40s} {count:6,d}")

    print("\nPrepared dataset:")
    print(f"  Usable total: {len(converted):,}")
    print(f"  Train:        {len(train_rows):,}")
    print(f"  Validation:   {len(valid_rows):,}")
    print(f"  Test:         {len(test_rows):,}")
    print(f"  Output:       {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()