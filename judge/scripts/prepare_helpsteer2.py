from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

from datasets import load_dataset


SEED = 42
TRAIN_LIMIT = 5_000

OUTPUT_DIR = Path("data/helpsteer2")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ATTRIBUTES = (
    "helpfulness",
    "correctness",
    "coherence",
    "complexity",
    "verbosity",
)

SYSTEM_PROMPT = """You are a strict evaluator of AI-generated responses.

Evaluate the candidate response relative to the user's prompt on five dimensions.
Every score must be an integer from 0 through 4, where 0 is worst and 4 is best.

Definitions:
- helpfulness: overall usefulness and relevance to the user's request
- correctness: factual and logical accuracy
- coherence: clarity, consistency, and organization
- complexity: intellectual or domain depth demonstrated
- verbosity: appropriateness of the amount of detail for the request

Return exactly one JSON object with these keys:
helpfulness, correctness, coherence, complexity, verbosity

Do not include Markdown, commentary, or additional keys."""


def convert_row(row: dict[str, Any]) -> dict[str, Any]:
    scores = {attribute: int(row[attribute]) for attribute in ATTRIBUTES}

    user_message = (
        "USER PROMPT:\n"
        f"{row['prompt']}\n\n"
        "CANDIDATE RESPONSE:\n"
        f"{row['response']}\n\n"
        "Evaluate the candidate response."
    )

    return {
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
            {
                "role": "assistant",
                "content": json.dumps(scores, ensure_ascii=False),
            },
        ]
    }


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as output_file:
        for row in rows:
            output_file.write(
                json.dumps(convert_row(row), ensure_ascii=False) + "\n"
            )


def main() -> None:
    print("Downloading nvidia/HelpSteer2...")
    dataset = load_dataset("nvidia/HelpSteer2")

    # A 5,000-example subset is sufficient for the first pipeline proof.
    train_dataset = dataset["train"].shuffle(seed=SEED)
    train_count = min(TRAIN_LIMIT, len(train_dataset))
    train_rows = [
        dict(row)
        for row in train_dataset.select(range(train_count))
    ]

    # Keep entire prompts together so responses to the same prompt do not
    # appear in both validation and test sets.
    validation_rows = [dict(row) for row in dataset["validation"]]

    unique_prompts = sorted({row["prompt"] for row in validation_rows})
    random.Random(SEED).shuffle(unique_prompts)

    split_index = len(unique_prompts) // 2
    valid_prompts = set(unique_prompts[:split_index])
    test_prompts = set(unique_prompts[split_index:])

    valid_rows = [
        row for row in validation_rows
        if row["prompt"] in valid_prompts
    ]
    test_rows = [
        row for row in validation_rows
        if row["prompt"] in test_prompts
    ]

    write_jsonl(OUTPUT_DIR / "train.jsonl", train_rows)
    write_jsonl(OUTPUT_DIR / "valid.jsonl", valid_rows)
    write_jsonl(OUTPUT_DIR / "test.jsonl", test_rows)

    print(f"train.jsonl: {len(train_rows):,}")
    print(f"valid.jsonl: {len(valid_rows):,}")
    print(f"test.jsonl:  {len(test_rows):,}")
    print(f"Output: {OUTPUT_DIR.resolve()}")


if __name__ == "__main__":
    main()
