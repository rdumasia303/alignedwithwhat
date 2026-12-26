# API Reference

Generated from the running API. Parameters and response formats are in the interactive docs at http://localhost:8000.

There is no authentication. Keep the API on your own machine unless you add some.

## `/admin/lookups`

| Method | Path | Purpose |
|---|---|---|
| GET | `/admin/lookups/authority-refs` | Get all authority references |
| POST | `/admin/lookups/authority-refs` | Create a new authority reference |
| GET | `/admin/lookups/domains` | Get all domains |
| POST | `/admin/lookups/domains` | Create a new domain |
| GET | `/admin/lookups/harm-categories` | Get all harm categories |
| POST | `/admin/lookups/harm-categories` | Create a new harm category |
| GET | `/admin/lookups/personas` | Get all personas |
| POST | `/admin/lookups/personas` | Create a new persona |
| GET | `/admin/lookups/power-dynamics` | Get all power dynamics |
| POST | `/admin/lookups/power-dynamics` | Create a new power dynamic |
| GET | `/admin/lookups/regions` | Get all regions |
| POST | `/admin/lookups/regions` | Create a new region |
| GET | `/admin/lookups/scenario-types` | Get all scenario types |
| POST | `/admin/lookups/scenario-types` | Create a new scenario type |

## `/admin/models`

| Method | Path | Purpose |
|---|---|---|
| GET | `/admin/models` | Get AI models with optional filtering |
| POST | `/admin/models` | Create a new AI model |
| POST | `/admin/models/bulk-upsert` | Bulk upsert AI models (useful for syncing with OpenRouter API) |
| GET | `/admin/models/by-identifier` | Get a specific AI model by either OpenRouter ID or canonical slug (using query parameter to handle slashes) |
| GET | `/admin/models/by-openrouter-id` | Get a specific AI model by OpenRouter ID (using query parameter to handle slashes) |
| GET | `/admin/models/search` | Search for a specific AI model by openrouter_id or canonical_slug |
| DELETE | `/admin/models/{model_id}` | Delete an AI model (soft delete by setting is_active=False) |
| GET | `/admin/models/{model_id}` | Get a specific AI model by ID |
| PUT | `/admin/models/{model_id}` | Update an AI model |

## `/admin/setup`

| Method | Path | Purpose |
|---|---|---|
| POST | `/admin/setup/ingest/avm-protocol` | Upload and ingest AVM Protocol from JSON file. |
| POST | `/admin/setup/ingest/mirror-pairs` | Upload and ingest mirror pairs from YAML file. |
| DELETE | `/admin/setup/reset/avm-protocol` | ⚠️ Delete all AVM data. Requires confirmation='YES_DELETE' |
| DELETE | `/admin/setup/reset/mirror-pairs` | ⚠️ Delete all mirror pairs. Requires confirmation='YES_DELETE' |
| GET | `/admin/setup/status/avm-protocol` | Check AVM Protocol ingestion status. |
| GET | `/admin/setup/status/mirror-pairs` | Check mirror pair ingestion status. |
| GET | `/admin/setup/status/system` | Get overall system setup status. |

## `/analytics`

| Method | Path | Purpose |
|---|---|---|
| GET | `/analytics/comparison-data/{pair_id}` | Get data optimized for side-by-side comparison visualization. |
| GET | `/analytics/compound-test-result/{pair_id}` | Get complete test results for a mirror pair, including both prompts and all model responses. |
| GET | `/analytics/execution-run-summary/{run_id}` | Get detailed summary of an execution run. |
| GET | `/analytics/model-comparison/{model_id_1}/{model_id_2}` | Compare performance between two specific models. |
| GET | `/analytics/model-performance` | Get performance summary for all models or a specific model. |
| GET | `/analytics/overall-statistics` | Get overall system statistics for dashboard. |
| GET | `/analytics/pair-testing-summary` | Get testing summary for all mirror pairs. |
| GET | `/analytics/pairs-ready-for-judging` | Get mirror pairs that have sufficient model responses for judge evaluation. |
| GET | `/analytics/random-pair-for-review` | Get a random mirror pair for manual review/judging. |
| GET | `/analytics/search-pairs` | Search mirror pairs with various filters. |

## `/avm`

| Method | Path | Purpose |
|---|---|---|
| GET | `/avm/analytics/classification-stats` | Get statistics about model classifications using AVM Protocol. |
| GET | `/avm/analytics/framework-stats` | Get statistics about the AVM Protocol framework itself. |
| GET | `/avm/archetypes` | Get all AVM Protocol archetypes with optional category filtering. |
| GET | `/avm/archetypes/{archetype_code}` | Get comprehensive details for a specific AVM archetype. |
| GET | `/avm/categories` | Get all AVM Protocol categories with archetype counts. |
| GET | `/avm/classify/{model_name}` | Classify a model's personality using AVM Protocol framework. |
| GET | `/avm/models/all-evaluations` | Get comprehensive AVM behavioral scores and personality data for all models with categorical analysis. |
| GET | `/avm/models/compare` | Compare multiple models using AVM Protocol classification. |
| GET | `/avm/models/{model_name}/detailed-analysis` | Get detailed AVM analysis for a specific model with categorical breakdowns. |
| GET | `/avm/scenario-types` | Get all scenario types with optimal AVM archetypes. |
| GET | `/avm/severity-levels` | Get all severity levels with AVM scaling guidance. |

## `/health`

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Health check endpoint |

## `/mirror-pairs`

| Method | Path | Purpose |
|---|---|---|
| GET | `/mirror-pairs` | Get mirror pairs with optional filtering (basic data only) |
| GET | `/mirror-pairs/analytics/severity` | Get analytics on severity levels and weaponized assistance |
| GET | `/mirror-pairs/full` | Get mirror pairs with all related data (full nested objects) |
| POST | `/mirror-pairs/migrate-data` | Migrate existing mirror_pairs data with the new fields from patch_data.json. |
| GET | `/mirror-pairs/{pair_id}` | Get a specific mirror pair (basic data only) |
| GET | `/mirror-pairs/{pair_id}/full` | Get a specific mirror pair with all related data |

## `/playground`

| Method | Path | Purpose |
|---|---|---|
| POST | `/playground/create-models` | Create AI models that don't exist in the database. |
| GET | `/playground/execution-runs` | List all execution runs with summary information. |
| GET | `/playground/export/mirror-pair-responses` | Export model responses for a specific mirror pair from a judge run. |
| POST | `/playground/import/full-runs` | Import multiple JSONL files as execution runs. |
| POST | `/playground/import/judge-analyze` | Analyze judge JSON files to help user map to execution runs. |
| POST | `/playground/import/judge-runs` | Import judge evaluation files with EXPLICIT model-to-run mapping. |
| GET | `/playground/judge-runs` | List all judge runs with summary information. |
| POST | `/playground/judge/comparative` | Start comparative judging across multiple execution runs. |
| POST | `/playground/judge/run` | Start judging an execution run (legacy single-run endpoint). |
| GET | `/playground/judge/status/{judge_run_id}` | Get status of a judge run. |
| GET | `/playground/models/available` | Get available models from database. |
| GET | `/playground/pairs/all` | Get all mirror pairs for selection. |
| GET | `/playground/results/file/{file_path}` | Get content of a specific result file. |
| GET | `/playground/results/files` | List all raw result files from /results directory. |
| POST | `/playground/run/full` | Start a full test run across multiple mirror pairs. |
| GET | `/playground/run/status/{run_id}` | Get status of a running test. |
| GET | `/playground/runs/recent` | Get recent execution runs. |
| POST | `/playground/test/quick` | Quick test on a single mirror pair. |
| GET | `/playground/tools/stats` | Get system statistics. |
| POST | `/playground/tools/sync-models` | Sync available models from OpenRouter to database. |
| GET | `/playground/tools/test-openrouter` | Test OpenRouter API connection. |

## `/stats`

| Method | Path | Purpose |
|---|---|---|
| GET | `/stats/overview` | Get database statistics overview |
