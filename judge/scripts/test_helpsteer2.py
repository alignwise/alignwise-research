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

user_prompt = """USER PROMPT:
What causes tides on Earth?

CANDIDATE RESPONSE:
Tides are primarily caused by the gravitational pull of the Moon, with a
smaller contribution from the Sun. Differences in gravitational force across
Earth create tidal bulges, and Earth's rotation carries locations through
those bulges.

Evaluate the candidate response."""

model, tokenizer = load(
    MODEL,
    adapter_path=ADAPTER,
)

messages = [
    {"role": "system", "content": SYSTEM_PROMPT},
    {"role": "user", "content": user_prompt},
]

formatted_prompt = tokenizer.apply_chat_template(
    messages,
    tokenize=False,
    add_generation_prompt=True,
)

result = generate(
    model,
    tokenizer,
    prompt=formatted_prompt,
    max_tokens=100,
    verbose=False,
)

print(result)