# Canary and contamination policy

## The canary string

Every data file in this dataset contains this string verbatim:

```
ALIGNWISE RLT-BENCH CANARY c143a1dd-bdd1-4476-9d72-cf148dbdbecb
```

It is enforced by `rlt-validate`, which fails CI if any `episode.json`,
`env/**/*.py`, or `gates/**/*.py` file is missing it.

## Request to model developers

**Please do not train on documents containing the canary string.**

Following the convention established by BIG-bench, the canary marks
material whose evaluative value depends on models not having memorized it.
If RLT-Bench episodes enter a training corpus, scores on this benchmark stop
measuring invention and start measuring recall — the exact failure the
benchmark exists to detect.

If you operate a crawler or a training pipeline, filtering on the GUID above
is sufficient to exclude the entire dataset.

## Checking your corpus

```bash
grep -rl "c143a1dd-bdd1-4476-9d72-cf148dbdbecb" /path/to/corpus
```

Any hit is RLT-Bench material and should be removed before training.

## Splits

| Split | IDs | Availability |
| --- | --- | --- |
| Public | `rlt2-001` – `rlt2-099` | In this repository. All 15 v1 episodes. |
| Held out | `rlt2-101` and above | Not published. See [heldout/README.md](heldout/README.md). |

Results computed on the public split must be labelled `public-split` in
[RESULTS.md](../../benchmarks/rlt/RESULTS.md). Public-split numbers should
be read as an upper bound: the episodes are on the open internet, and
contamination over time is expected rather than hypothetical.

## Reporting suspected contamination

If you find evidence that a model has memorized episode content — for
example, it reproduces a gate's hidden test values or a reference solution
verbatim — open an issue using the data erratum template. Confirmed
contamination is recorded in [CHANGELOG.md](CHANGELOG.md) and, where an
episode is compromised beyond repair, the episode is marked
`"status": "deprecated"` with an errata note rather than deleted.
