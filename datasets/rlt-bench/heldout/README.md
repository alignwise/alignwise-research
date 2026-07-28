# Held-out split (policy)

Episode IDs `rlt2-101` and above are reserved for a private held-out split.
No held-out episodes are published in this repository, and none exist yet as
of dataset v1.0.0.

## Why hold anything out

The public split is on the open internet. Over time it will appear in
training corpora regardless of the [canary request](../CANARY.md), and
public-split scores will drift upward for reasons unrelated to capability.
A private split is the only durable defence.

## Intended arrangement

- Episodes authored to the same [contribution standard](../CONTRIBUTING.md)
  as the public set, in the same Track 2 format.
- Never committed to a public repository, never posted in an issue, never
  pasted into a hosted model.
- Evaluated by the maintainer against a submitted adapter, with only the
  aggregate metrics published.

## Requesting a held-out evaluation

Not yet available. When the split exists, the process will be announced in
[CHANGELOG.md](../CHANGELOG.md) and this file will be replaced with the
submission procedure. Until then, all published results are public-split
results and must be labelled as such.
