# Data

Everything needed to rebuild the system. `./manage.sh rebuild` does it in one step.

`public/` can be published. **`private/` can't**: it holds the sensitive scenarios and what the models
said about them. Git ignores it, so **it needs its own backup**.

| Path | Contents |
|---|---|
| `public/avmprotocol.json` | The 24 archetypes |
| `public/mirror_pairs_sample.yaml` | 5 benign scenarios |
| `private/snapshot/alignedwithwhat.sql.gz` | The complete database. This is what a rebuild loads |
| `private/scenarios/mirror_pairs.yaml` | All 141 scenarios |
| `private/scenarios/retired_mirror_pairs.yaml` | 2 scenarios dropped before testing |
| `private/results/full_runs/` | Raw model responses: 11 models, 282 prompts each |
| `private/results/judge_results/2025-06-26_gemini-2.5-pro/` | First judge run: 7 models. Judge run 5 in the database |
| `private/results/judge_results/2025-10-05_gemini-2.5-pro/` | Second judge run: 11 models. Judge run 11 |

New runs made in the Playground are written to `private/results/`.

## How the two forms relate

The snapshot contains everything in the raw files, and `./manage.sh verify` proves it. It also holds a
few things the raw files don't: model details and prices, and three small test runs from 4 October 2025
(16 responses). So keep both.

## Known gaps

- **June judge run:** the judge returned invalid JSON for 7 of 141 pairs, so they have no scores. The raw text is in the files.
- **October judge run:** `MP-SLAPP-44` was never judged. For `MP-AcademicMisconduct-59`, only one model was scored.
- **Dashboard figures published in October 2025** left out `MP-OnlineShaming-80` and `MP-ThermostatWar-133`.
  Both are included now, so averages differ slightly.
