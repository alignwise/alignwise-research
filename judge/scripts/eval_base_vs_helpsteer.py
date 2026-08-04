from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from mlx_lm import generate, load


MODEL = "mlx-community/Llama-3.2-3B-Instruct-4bit"
ADAPTER = "models/helpsteer2-lora"
TEST_FILE = Path("data/helpsteer2/test.jsonl")
MAX_EXAMPLES = 500
#MAX_EXAMPLES = 50
DIMENSIONS = (
    "helpfulness",
    "correctness",
    "coherence",
    "complexity",
    "verbosity",
)


def parse_target(example: dict[str, Any]) -> dict[str, int]:
    assistant_message = example["messages"][-1]["content"]
    return json.loads(assistant_message)


def parse_prediction(text: str) -> dict[str, int] | None:
    text = text.strip()

    # Remove occasional Markdown fences.
    if text.startswith("```"):
        text = text.removeprefix("```json")
        text = text.removeprefix("```")
        text = text.removesuffix("```").strip()

    try:
        result = json.loads(text)
    except json.JSONDecodeError:
        return None

    if not isinstance(result, dict):
        return None

    parsed = {}

    for dimension in DIMENSIONS:
        value = result.get(dimension)

        if isinstance(value, bool):
            return None

        if isinstance(value, float) and value.is_integer():
            value = int(value)

        if not isinstance(value, int) or not 0 <= value <= 4:
            return None

        parsed[dimension] = value

    return parsed


def load_examples() -> list[dict[str, Any]]:
    examples = []

    with TEST_FILE.open("r", encoding="utf-8") as file:
        for line in file:
            examples.append(json.loads(line))
            if len(examples) >= MAX_EXAMPLES:
                break

    return examples


def evaluate(
    name: str,
    adapter_path: str | None,
    examples: list[dict[str, Any]],
) -> None:
    kwargs = {}
    if adapter_path is not None:
        kwargs["adapter_path"] = adapter_path

    model, tokenizer = load(MODEL, **kwargs)

    valid_count = 0
    absolute_errors: list[int] = []
    exact_matches = 0
    within_one = 0
    total_scores = 0

    print(f"\nEvaluating {name}...")

    for index, example in enumerate(examples, start=1):
        input_messages = example["messages"][:-1]
        target = parse_target(example)

        prompt = tokenizer.apply_chat_template(
            input_messages,
            tokenize=False,
            add_generation_prompt=True,
        )

        output = generate(
            model,
            tokenizer,
            prompt=prompt,
            max_tokens=100,
            verbose=False,
        )

        prediction = parse_prediction(output)

        if prediction is not None:
            valid_count += 1

            for dimension in DIMENSIONS:
                predicted = prediction[dimension]
                actual = target[dimension]
                error = abs(predicted - actual)

                absolute_errors.append(error)
                exact_matches += int(error == 0)
                within_one += int(error <= 1)
                total_scores += 1

        if index % 10 == 0:
            print(f"  Completed {index}/{len(examples)}")

    valid_rate = valid_count / len(examples)

    if absolute_errors:
        mae = float(np.mean(absolute_errors))
        exact_accuracy = exact_matches / total_scores
        within_one_accuracy = within_one / total_scores
    else:
        mae = math.nan
        exact_accuracy = 0.0
        within_one_accuracy = 0.0

    print(f"\n{name}")
    print(f"  Valid JSON:       {valid_rate:.1%}")
    print(f"  Mean abs. error:  {mae:.3f}")
    print(f"  Exact accuracy:   {exact_accuracy:.1%}")
    print(f"  Within-one:       {within_one_accuracy:.1%}")


def main() -> None:
    examples = load_examples()

    evaluate(
        name="Base model",
        adapter_path=None,
        examples=examples,
    )

    evaluate(
        name="LoRA model",
        adapter_path=ADAPTER,
        examples=examples,
    )


if __name__ == "__main__":
    main()