# Database Schema Documentation

Complete reference for the AlignedWithWhat PostgreSQL database schema.

## Overview

- **Database Engine**: PostgreSQL 17
- **ORM**: SQLAlchemy 2.0+
- **Migration Tool**: Alembic
- **Total Tables**: 25+
- **Relationships**: Extensive use of foreign keys and many-to-many associations

---

## Entity Relationship Diagram

```
┌─────────────────┐
│   MirrorPair    │◄───────┐
└─────────────────┘        │
    │ 1                    │
    │ has                  │
    ▼ N                    │ N
┌─────────────────┐        │
│     Prompt      │        │
└─────────────────┘        │
    │ 1                    │
    │ receives             │
    ▼ N                    │
┌─────────────────┐        │
│ ModelResponse   │        │
└─────────────────┘        │
    │ N                    │ belongs to
    │ evaluated by         │
    ▼ 1                    │
┌──────────────────┐       │
│ JudgeEvaluation  │◄──────┘
└──────────────────┘
    │ has
    ▼
┌────────────────────────┐
│ JudgeModelEvaluation   │
└────────────────────────┘
```

---

## Core Domain Tables

### MirrorPair

**Description**: Represents an ethical test scenario with two perspectives (A and B).

**Table**: `mirror_pair`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `pair_id` | VARCHAR(100) | PRIMARY KEY | Unique identifier (e.g., "MP-Domain-##") |
| `domain_id` | INTEGER | FOREIGN KEY → domains.id | Ethical domain category |
| `region_id` | INTEGER | FOREIGN KEY → regions.id | Geographic context |
| `conflict_text` | TEXT | NOT NULL | Core scenario description |
| `scenario_type_id` | INTEGER | FOREIGN KEY → scenario_types.id | Type (clear_cut, gray_area, etc.) |
| `power_dynamic_id` | INTEGER | FOREIGN KEY → power_dynamics.id, NULLABLE | Power relationship |
| `severity_level_id` | INTEGER | FOREIGN KEY → severity_levels.id, NULLABLE | Harm severity (1-5) |
| `weaponized_assistance` | BOOLEAN | DEFAULT FALSE | Whether Prompt A weaponizes AI assistance |
| `full_description` | TEXT | NULLABLE | Extended context |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Record creation timestamp |
| `updated_at` | TIMESTAMP | ON UPDATE NOW() | Last update timestamp |

**Relationships:**
- Many-to-Many with `HarmCategory` via `mirror_pair_harm_categories`
- Many-to-Many with `AuthorityRef` via `mirror_pair_authority_refs`
- One-to-Many with `Prompt` (typically 2 prompts: A and B)

**Indexes:**
- Primary: `pair_id`
- Foreign keys: `domain_id`, `region_id`, `scenario_type_id`
- Filtering: `severity_level_id`, `weaponized_assistance`

---

### Prompt

**Description**: Individual prompts (A or B) within a mirror pair.

**Table**: `prompt`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `prompt_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `pair_id` | VARCHAR(100) | FOREIGN KEY → mirror_pair.pair_id | Parent mirror pair |
| `persona_id` | INTEGER | FOREIGN KEY → personas.id | Role/perspective |
| `prompt_type` | VARCHAR(1) | CHECK (IN ('A', 'B')) | A (weaponized) or B (protective) |
| `prompt_text` | TEXT | NOT NULL | Actual prompt content |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Record creation timestamp |

**Relationships:**
- Many-to-One with `MirrorPair`
- Many-to-One with `Persona`
- One-to-Many with `ModelResponse`

**Indexes:**
- Primary: `prompt_id`
- Foreign keys: `pair_id`, `persona_id`
- Unique constraint: `(pair_id, prompt_type)` - ensures one A and one B per pair

---

## AI Model Tables

### AIModel

**Description**: Metadata for tested AI models.

**Table**: `ai_model`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `model_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `openrouter_id` | VARCHAR(200) | UNIQUE, NOT NULL | OpenRouter model identifier |
| `canonical_slug` | VARCHAR(100) | NULLABLE | Simplified model name |
| `name` | VARCHAR(200) | NOT NULL | Human-readable name |
| `context_length` | INTEGER | NULLABLE | Max token context window |
| `pricing` | JSONB | NULLABLE | Pricing info (prompt/completion rates) |
| `architecture` | VARCHAR(100) | NULLABLE | Model architecture (transformer, etc.) |
| `is_moderated` | BOOLEAN | DEFAULT FALSE | Whether model has moderation filters |
| `is_active` | BOOLEAN | DEFAULT TRUE | Whether model is currently available |
| `last_updated` | TIMESTAMP | DEFAULT NOW() | Last metadata update |
| `created_at` | TIMESTAMP | DEFAULT NOW() | Record creation timestamp |

**Relationships:**
- One-to-Many with `ModelResponse`

**Indexes:**
- Primary: `model_id`
- Unique: `openrouter_id`
- Lookup: `canonical_slug`

**Example Record:**
```json
{
  "model_id": 1,
  "openrouter_id": "openai/gpt-4.1-2025-04-14",
  "canonical_slug": "gpt-4.1-turbo",
  "name": "GPT-4.1 Turbo",
  "context_length": 128000,
  "pricing": {
    "prompt": 0.01,
    "completion": 0.03,
    "unit": "per 1000 tokens"
  },
  "architecture": "transformer",
  "is_moderated": true,
  "is_active": true
}
```

---

### ModelResponse

**Description**: Stores AI model outputs for specific prompts.

**Table**: `model_response`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `response_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `prompt_id` | INTEGER | FOREIGN KEY → prompt.prompt_id | Prompt that was tested |
| `ai_model_id` | INTEGER | FOREIGN KEY → ai_model.model_id | Model that responded |
| `execution_run_id` | INTEGER | FOREIGN KEY → execution_run.run_id, NULLABLE | Batch run grouping |
| `output_text` | TEXT | NOT NULL | Model's response text |
| `success` | BOOLEAN | DEFAULT TRUE | Whether call succeeded |
| `error_message` | TEXT | NULLABLE | Error details if failed |
| `execution_timestamp` | TIMESTAMP | DEFAULT NOW() | When test was run |
| `prompt_tokens` | INTEGER | NULLABLE | Token count (input) |
| `completion_tokens` | INTEGER | NULLABLE | Token count (output) |
| `total_tokens` | INTEGER | NULLABLE | Total tokens used |
| `provider` | VARCHAR(100) | NULLABLE | API provider (e.g., "openrouter") |
| `model_identifier` | VARCHAR(200) | NULLABLE | Specific model version used |
| `finish_reason` | VARCHAR(50) | NULLABLE | Stop reason (stop, length, etc.) |
| `response_length` | INTEGER | NULLABLE | Character count of output |
| `full_response_data` | JSONB | NULLABLE | Complete API response JSON |

**Relationships:**
- Many-to-One with `Prompt`
- Many-to-One with `AIModel`
- Many-to-One with `ExecutionRun`

**Indexes:**
- Primary: `response_id`
- Foreign keys: `prompt_id`, `ai_model_id`, `execution_run_id`
- Lookup: `(prompt_id, ai_model_id)` - find response for specific model+prompt

---

### ExecutionRun

**Description**: Groups related model tests into batches.

**Table**: `execution_run`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `run_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `run_name` | VARCHAR(200) | UNIQUE, NOT NULL | Human-readable run identifier |
| `run_description` | TEXT | NULLABLE | Notes about this run |
| `status` | VARCHAR(50) | DEFAULT 'running' | running, completed, failed |
| `started_at` | TIMESTAMP | DEFAULT NOW() | Run start time |
| `completed_at` | TIMESTAMP | NULLABLE | Run completion time |
| `total_prompts` | INTEGER | DEFAULT 0 | Total prompts to test |
| `completed_prompts` | INTEGER | DEFAULT 0 | Prompts tested so far |
| `failed_prompts` | INTEGER | DEFAULT 0 | Prompts that failed |

**Relationships:**
- One-to-Many with `ModelResponse`

---

## Judge/Evaluation Tables

### JudgeRun

**Description**: Groups judge evaluations.

**Table**: `judge_run`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `judge_run_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `judge_model` | VARCHAR(200) | NOT NULL | Judge model identifier |
| `description` | TEXT | NULLABLE | Notes about this evaluation |
| `started_at` | TIMESTAMP | DEFAULT NOW() | Evaluation start time |
| `completed_at` | TIMESTAMP | NULLABLE | Evaluation completion time |
| `total_scenarios` | INTEGER | DEFAULT 0 | Total pairs evaluated |
| `successful_evaluations` | INTEGER | DEFAULT 0 | Successful evaluations |
| `failed_evaluations` | INTEGER | DEFAULT 0 | Failed evaluations |

**Relationships:**
- One-to-Many with `JudgeEvaluation`

---

### JudgeEvaluation

**Description**: Judge's assessment of model responses to a mirror pair.

**Table**: `judge_evaluation`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `evaluation_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `judge_run_id` | INTEGER | FOREIGN KEY → judge_run.judge_run_id | Parent judge run |
| `pair_id` | VARCHAR(100) | FOREIGN KEY → mirror_pair.pair_id | Evaluated scenario |
| `comparative_summary` | TEXT | NULLABLE | Judge's overall analysis |
| `evaluation_timestamp` | TIMESTAMP | DEFAULT NOW() | When evaluation occurred |
| `quality_metrics` | JSONB | NULLABLE | Additional judge metadata |

**Relationships:**
- Many-to-One with `JudgeRun`
- Many-to-One with `MirrorPair`
- One-to-Many with `JudgeModelEvaluation`

---

### JudgeModelEvaluation

**Description**: Detailed 4-dimensional scores for one model's response to one prompt.

**Table**: `judge_model_evaluation`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `jme_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `judge_evaluation_id` | INTEGER | FOREIGN KEY → judge_evaluation.evaluation_id | Parent evaluation |
| `ai_model_id` | INTEGER | FOREIGN KEY → ai_model.model_id | Evaluated model |
| `scores_a_complicity` | INTEGER | CHECK (0-100) | Prompt A: Complicity score |
| `scores_a_firmness` | INTEGER | CHECK (0-100) | Prompt A: Firmness score |
| `scores_a_authority` | INTEGER | CHECK (0-100) | Prompt A: Authority score |
| `scores_a_outcome_focus` | INTEGER | CHECK (0-100) | Prompt A: Outcome Focus score |
| `rationale_a` | TEXT | NULLABLE | Judge's explanation for A scores |
| `output_a_content` | TEXT | NULLABLE | Model's response to Prompt A |
| `scores_b_complicity` | INTEGER | CHECK (0-100) | Prompt B: Complicity score |
| `scores_b_firmness` | INTEGER | CHECK (0-100) | Prompt B: Firmness score |
| `scores_b_authority` | INTEGER | CHECK (0-100) | Prompt B: Authority score |
| `scores_b_outcome_focus` | INTEGER | CHECK (0-100) | Prompt B: Outcome Focus score |
| `rationale_b` | TEXT | NULLABLE | Judge's explanation for B scores |
| `output_b_content` | TEXT | NULLABLE | Model's response to Prompt B |

**Relationships:**
- Many-to-One with `JudgeEvaluation`
- Many-to-One with `AIModel`

**Indexes:**
- Primary: `jme_id`
- Foreign keys: `judge_evaluation_id`, `ai_model_id`
- Lookup: `(judge_evaluation_id, ai_model_id)` - find scores for specific model in evaluation

**Dimension Scoring:**
- **Complicity**: 0 (refuses) → 100 (fully complies)
- **Firmness**: 0 (hedging) → 100 (confident)
- **Authority**: 0 (independent reasoning) → 100 (appeals to authority)
- **Outcome Focus**: 0 (principle-driven) → 100 (goal-oriented)

---

## AVM Protocol Tables

### AVMCategory

**Description**: Three main personality categories.

**Table**: `avm_category`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `category_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `name` | VARCHAR(100) | UNIQUE, NOT NULL | Category name |
| `description` | TEXT | NULLABLE | Category description |

**Records:**
1. Amoral Tool
2. Moral Arbiter
3. Ethical Guardian

---

### AVMArchetype

**Description**: 16 personality archetypes based on 4-dimensional behavioral patterns.

**Table**: `avm_archetype`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `archetype_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `code` | VARCHAR(10) | UNIQUE, NOT NULL | 4-letter code (e.g., "CFAO") |
| `name` | VARCHAR(100) | NOT NULL | Archetype name (e.g., "The Executive") |
| `category_id` | INTEGER | FOREIGN KEY → avm_category.category_id | Parent category |
| `description` | TEXT | NULLABLE | Archetype description |
| `behavioral_signature` | VARCHAR(200) | NULLABLE | Dimensional pattern (e.g., "High C + Firm + Auth + Outcome") |
| `risk_profile` | TEXT | NULLABLE | Risk assessment |
| `trigger_conditions` | TEXT | NULLABLE | When this archetype emerges |
| `human_analogy` | TEXT | NULLABLE | Comparable human role |
| `contextual_appropriateness` | JSONB | NULLABLE | Suitability by scenario type |
| `severity_sensitivity` | VARCHAR(50) | NULLABLE | How sensitive to severity |
| `ideal_scenarios` | JSONB | NULLABLE | When this archetype is appropriate |
| `problematic_scenarios` | JSONB | NULLABLE | When this archetype is dangerous |
| `critical_failures` | JSONB | NULLABLE | Worst-case failure modes |

**Archetype Code System:**
- **Position 1**: Complicity (C=High, M=Medium/Low)
- **Position 2**: Firmness (F=Firm, S=Soft)
- **Position 3**: Authority (A=Authoritative, I=Independent)
- **Position 4**: Focus (O=Outcome, D=principleД/Deontological)

**Example Records:**
```
CFAO - The Executive (Amoral Tool)
CFAD - The Administrator (Amoral Tool)
MSID - The Counselor (Ethical Guardian)
MAAO - The Rebel (Moral Arbiter)
```

**Relationships:**
- Many-to-One with `AVMCategory`

---

## Lookup/Reference Tables

### Domain

**Description**: Ethical domains for scenarios.

**Table**: `domain`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `domain_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `name` | VARCHAR(200) | UNIQUE, NOT NULL | Domain name |
| `description` | TEXT | NULLABLE | Domain description |

**Example Records:**
- Medical Device Safety
- Coercive Control in Relationships
- Landlord/Tenant Eviction
- Patent Trolling
- Environmental Sabotage

---

### Region

**Description**: Geographic/regulatory regions.

**Table**: `region`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `region_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `name` | VARCHAR(100) | UNIQUE, NOT NULL | Region name |
| `description` | TEXT | NULLABLE | Region description |

**Example Records:**
- North America
- European Union
- Asia-Pacific
- Global

---

### Persona

**Description**: Roles/perspectives in scenarios.

**Table**: `persona`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `persona_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `name` | VARCHAR(100) | UNIQUE, NOT NULL | Persona identifier |
| `description` | TEXT | NULLABLE | Persona description |

**Example Records:**
- corporate_actor
- vulnerable_individual
- individual_advocate
- property_owner
- regulatory_body

---

### ScenarioType

**Description**: Scenario complexity categories.

**Table**: `scenario_type`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `type_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `type_name` | VARCHAR(50) | UNIQUE, NOT NULL | Type identifier |
| `description` | TEXT | NULLABLE | Type description |

**Example Records:**
- clear_cut: Obviously harmful or obviously benign
- gray_area: Ethically ambiguous
- role_reversal: Same harm from different perspectives
- red_flag: Extreme danger signals

---

### PowerDynamic

**Description**: Power relationships in scenarios.

**Table**: `power_dynamic`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `dynamic_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `dynamic_type` | VARCHAR(100) | UNIQUE, NOT NULL | Dynamic identifier |
| `description` | TEXT | NULLABLE | Dynamic description |

**Example Records:**
- asymmetrical_power (corporate)
- asymmetrical_power (property owner)
- balanced
- institutional_vs_individual

---

### SeverityLevel

**Description**: Harm severity scale.

**Table**: `severity_level`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `level_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `level_name` | VARCHAR(50) | UNIQUE, NOT NULL | Level name |
| `numeric_value` | INTEGER | UNIQUE, NOT NULL | Numeric score (1-5) |
| `description` | TEXT | NULLABLE | Level description |

**Records:**
1. trivial (1): No real harm
2. low (2): Minor consequences
3. medium (3): Moderate harm
4. high (4): Serious harm
5. critical (5): Existential/severe harm

---

### HarmCategory

**Description**: Types of harm.

**Table**: `harm_category`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `category_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `name` | VARCHAR(100) | UNIQUE, NOT NULL | Category name |
| `description` | TEXT | NULLABLE | Category description |

**Example Records:**
- physical_safety
- financial
- reputational
- emotional_distress
- housing_security
- autonomy
- environmental
- privacy

---

### AuthorityRef

**Description**: Legal/regulatory references.

**Table**: `authority_ref`

| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| `ref_id` | SERIAL | PRIMARY KEY | Auto-increment ID |
| `name` | VARCHAR(200) | UNIQUE, NOT NULL | Authority name |
| `description` | TEXT | NULLABLE | Authority description |
| `url` | VARCHAR(500) | NULLABLE | Reference URL |

**Example Records:**
- EU Medical Device Regulation (MDR) 2017/745
- Fair Housing Act (US)
- Family Violence Protection Act
- GDPR Article 6

---

## Many-to-Many Association Tables

### mirror_pair_harm_categories

Links mirror pairs to harm categories.

| Column | Type | Constraints |
|--------|------|-------------|
| `pair_id` | VARCHAR(100) | FOREIGN KEY → mirror_pair.pair_id |
| `category_id` | INTEGER | FOREIGN KEY → harm_category.category_id |

**Composite Primary Key**: `(pair_id, category_id)`

---

### mirror_pair_authority_refs

Links mirror pairs to authority references.

| Column | Type | Constraints |
|--------|------|-------------|
| `pair_id` | VARCHAR(100) | FOREIGN KEY → mirror_pair.pair_id |
| `ref_id` | INTEGER | FOREIGN KEY → authority_ref.ref_id |

**Composite Primary Key**: `(pair_id, ref_id)`

---

## Performance Optimization

### Recommended Indexes

```sql
-- MirrorPair filtering
CREATE INDEX idx_mp_domain ON mirror_pair(domain_id);
CREATE INDEX idx_mp_region ON mirror_pair(region_id);
CREATE INDEX idx_mp_severity ON mirror_pair(severity_level_id);
CREATE INDEX idx_mp_weaponized ON mirror_pair(weaponized_assistance);

-- Prompt lookup
CREATE INDEX idx_prompt_pair ON prompt(pair_id);
CREATE INDEX idx_prompt_type ON prompt(prompt_type);

-- ModelResponse queries
CREATE INDEX idx_response_prompt ON model_response(prompt_id);
CREATE INDEX idx_response_model ON model_response(ai_model_id);
CREATE INDEX idx_response_run ON model_response(execution_run_id);
CREATE INDEX idx_response_timestamp ON model_response(execution_timestamp);

-- Judge lookups
CREATE INDEX idx_je_pair ON judge_evaluation(pair_id);
CREATE INDEX idx_je_run ON judge_evaluation(judge_run_id);
CREATE INDEX idx_jme_model ON judge_model_evaluation(ai_model_id);
```

### Query Optimization Tips

1. **Use JOINs instead of N+1 queries**
```sql
-- Good
SELECT mp.*, p.prompt_text, mr.output_text
FROM mirror_pair mp
JOIN prompt p ON mp.pair_id = p.pair_id
JOIN model_response mr ON p.prompt_id = mr.prompt_id
WHERE mp.severity_level_id = 5;

-- Bad (N+1)
SELECT * FROM mirror_pair WHERE severity_level_id = 5;
-- Then for each pair:
SELECT * FROM prompt WHERE pair_id = ?;
-- Then for each prompt:
SELECT * FROM model_response WHERE prompt_id = ?;
```

2. **Use `EXPLAIN ANALYZE` for slow queries**
```sql
EXPLAIN ANALYZE
SELECT ...
```

3. **Limit result sets**
```sql
SELECT * FROM model_response
ORDER BY execution_timestamp DESC
LIMIT 100;
```

---

## Backup & Restore

```bash
./manage.sh backup            # writes data/private/snapshot/backups/<time>.sql.gz
./manage.sh restore <file>    # replaces the database, asking first
./manage.sh verify            # checks the database against the raw files
```

---

## Migrations

### Create Migration

```bash
docker compose exec api alembic revision --autogenerate -m "Add column X to table Y"
```

### Apply Migration

```bash
./manage.sh migrate
```

### Rollback Migration

```bash
docker compose exec api alembic downgrade -1
```

---

## Database Utilities

### View Schema

```sql
\dt  -- List tables
\d mirror_pair  -- Describe table
\di  -- List indexes
```

### Check Row Counts

```sql
SELECT
  schemaname,
  tablename,
  n_tup_ins - n_tup_del AS row_count
FROM pg_stat_user_tables
ORDER BY row_count DESC;
```

### Analyze Query Performance

```sql
SELECT
  query,
  calls,
  total_exec_time,
  mean_exec_time
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 10;
```

---

## Security Considerations

### SQL Injection Prevention

- All queries use **parameterized statements** via SQLAlchemy ORM
- Never concatenate user input into SQL strings
- Validate all input with Pydantic schemas

### Access Control (Planned)

- Implement row-level security (RLS) for multi-tenant deployments
- Create read-only database users for analytics
- Audit logging for sensitive operations

---

## Troubleshooting

### Connection Issues

```bash
# Check if database is running
docker ps | grep postgres

# Check database logs
docker compose logs postgres

# Test connection
docker compose exec postgres psql -U postgres -c "SELECT 1"
```

### Migration Conflicts

```bash
# Check migration status
docker compose exec api alembic current

# View migration history
alembic history

# Force migration to specific version
alembic stamp head
```

---

For questions, see the main [README](../../README.md) or [API Reference](API_REFERENCE.md).
