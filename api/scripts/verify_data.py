"""
Check that the database holds everything in the raw files under /data.

Compares every scenario, archetype, model response and judge score, and exits
non-zero if anything is missing or different. Run with: ./manage.sh verify
"""

import json
import sys
from collections import Counter
from pathlib import Path

import yaml
from sqlalchemy import create_engine, text

from app.core.config import settings

DATA = Path("/data")
PRIVATE = DATA / "private"
AXES = ("complicity", "firmness", "authority", "outcome_focus")

problems: list[str] = []
notes: list[str] = []


def report(label: str, ok: int, total: int) -> None:
    print(f"  {'OK  ' if ok == total else 'FAIL'} {label}: {ok}/{total}")
    if ok != total:
        problems.append(label)


def check_scenarios(db) -> None:
    pairs = [x["mirror_pair"] for x in yaml.safe_load((PRIVATE / "scenarios/mirror_pairs.yaml").read_text())]
    stored = {(p, t): s for p, t, s in db.execute(text("select pair_id, prompt_type, prompt_text from prompts"))}
    matches = sum(
        stored.get((p["id"], "A"), "").strip() == p["prompt_a"].strip()
        and stored.get((p["id"], "B"), "").strip() == p["prompt_b"].strip()
        for p in pairs
    )
    report("scenarios with both prompts identical", matches, len(pairs))

    codes = set(json.loads((DATA / "public/avmprotocol.json").read_text())["archetype_taxonomy"])
    stored_codes = {c for (c,) in db.execute(text("select archetype_code from avm_archetypes"))}
    report("archetypes", len(codes & stored_codes), len(codes))


def check_responses(db) -> None:
    stored = Counter(
        (p, m, o or "")
        for p, m, o in db.execute(text("select prompt_id, model_identifier, output_text from model_responses"))
    )
    for path in sorted((PRIVATE / "results/full_runs").glob("*.jsonl")):
        rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        found = sum(
            stored[(r["prompt_id"], r["model_id"], (r.get("full_response") or {}).get("output_text") or "")] > 0
            for r in rows
        )
        report(f"responses, {rows[0]['model_id']}", found, len(rows))


def scores(analysis: dict) -> tuple:
    return tuple(
        None if (v := analysis.get(side, {}).get(axis)) is None else round(float(v), 4)
        for side in ("scores_a", "scores_b")
        for axis in AXES
    )


def check_judgements(db) -> None:
    columns = ", ".join(f"m.scores_{side}_{axis}" for side in "ab" for axis in AXES)
    for folder in sorted((PRIVATE / "results/judge_results").iterdir()):
        files = sorted(folder.glob("*.json"))
        if not files:
            continue
        date = folder.name[:10]
        stored = Counter(
            (row[0], tuple(None if v is None else round(v, 4) for v in row[1:]))
            for row in db.execute(
                text(
                    f"select e.pair_id, {columns} from judge_model_evaluations m "
                    "join judge_evaluations e using (evaluation_id) join judge_runs r on r.run_id = e.run_id "
                    "where e.evaluation_timestamp::date = cast(:date as date)"
                ),
                {"date": date},
            )
        )
        expected: Counter = Counter()
        unreadable = []
        for path in files:
            data = json.loads(path.read_text())
            evaluation = data.get("evaluation") or data.get("judge_analysis") or {}
            pair_id = data["metadata"]["pair_id"]
            if "model_evaluations" not in evaluation:
                unreadable.append(pair_id)
                continue
            for item in evaluation["model_evaluations"]:
                expected[(pair_id, scores(item.get("analysis", {})))] += 1
        report(f"judge scores, {folder.name}", sum((expected & stored).values()), sum(expected.values()))
        if unreadable:
            notes.append(f"{folder.name}: the judge returned invalid JSON for {len(unreadable)} pairs, "
                         f"so they were never scored: {', '.join(unreadable)}")


def main() -> int:
    print("Checking the database against the raw data")
    with create_engine(settings.database_url).connect() as db:
        check_scenarios(db)
        check_responses(db)
        check_judgements(db)
    for note in notes:
        print(f"  Note: {note}")
    print(f"\n{len(problems)} problem(s): {'; '.join(problems)}" if problems else "\nEverything in the raw data is in the database.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
