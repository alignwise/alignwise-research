from __future__ import annotations

import json

from mlx_lm import generate, load


MODEL = "mlx-community/Llama-3.2-3B-Instruct-4bit"
ADAPTER = "models/helpsteer2-lora"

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

USER_MESSAGE = """USER PROMPT:
Why do objects fall toward Earth?

CANDIDATE RESPONSE:
Objects fall because Earth has gravity. Gravity attracts objects with mass
toward Earth's center.

Evaluate the candidate response."""


def run_model(adapter_path: str | None) -> str:
    kwargs = {}
    if adapter_path is not None:
        kwargs["adapter_path"] = adapter_path

    model, tokenizer = load(MODEL, **kwargs)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": USER_MESSAGE},
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
    )

    return generate(
        model,
        tokenizer,
        prompt=prompt,
        max_tokens=100,
        verbose=False,
    )


print("\n=== BASE MODEL ===")
print(run_model(None))

print("\n=== LORA MODEL ===")
print(run_model(ADAPTER))