# Maintenance policy

## Maintainer

Suman D. Roy, AlignWise AI — <roy@protofect.com>

Issues and pull requests are triaged monthly. Security-relevant reports
(for example, an episode that executes something it should not) are handled
as they arrive.

## Versioning

Two artifacts version independently:

| Artifact | Scheme | Tag |
| --- | --- | --- |
| Dataset (`datasets/rlt-bench/`) | semver in `VERSION` | `rlt-bench-vX.Y.Z` |
| Harness (`benchmarks/rlt/`) | semver in `VERSION` | `rlt-harness-vX.Y.Z` |

The harness declares which dataset versions it supports in
`rlt_bench/__init__.py` (`SUPPORTED_DATASET_VERSIONS`).

**Dataset semver:**

- **Patch** — an errata fix that does not change what a correct solution
  looks like: a typo, a clarified prompt, a gate bug that rejected valid
  work.
- **Minor** — new episodes added. Existing episodes unchanged, so prior
  per-episode results stay comparable; aggregate scores do not.
- **Major** — the episode schema changes, or existing episodes change in a
  way that alters scores. Prior results are not comparable and must be
  re-run.

## Released versions are immutable

Every release is a git tag. Once tagged, the files under that tag never
change. If an episode turns out to be wrong, the fix ships in a new version —
the old tag stays as it was, so any published result remains reproducible
against the exact data it was computed on.

## Errata and deprecation

Episodes are **never silently edited**. When an episode is found to be
broken, unsolvable, contaminated, or ambiguous:

1. An issue is filed with the data erratum template.
2. If it is repairable, the fix ships in a patch or minor release and is
   described in [CHANGELOG.md](CHANGELOG.md) with the affected version range.
3. If it is not repairable, the episode's `status` becomes `"deprecated"`
   and an `errata` field records what was wrong and which release retired
   it. The episode directory stays in the repository so old run records
   remain interpretable.

Deprecated episodes are excluded from aggregate scores by convention;
tooling should filter on `status == "active"`.

## What breaks a result

Results in [RESULTS.md](../../benchmarks/rlt/RESULTS.md) are annotated with
the harness and dataset versions they were produced under. When a major
dataset release lands, prior rows are moved to a historical section rather
than deleted — they were true measurements of a different instrument.

## Scope

The maintainer commits to: keeping CI green, triaging issues monthly,
reviewing episode contributions against [CONTRIBUTING.md](CONTRIBUTING.md),
and publishing errata promptly. The maintainer does not commit to running
third-party models on request, or to keeping the benchmark uncontaminated —
see [CANARY.md](CANARY.md).
