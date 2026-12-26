"""Judges sometimes mangle model names; imports must not lose those scores."""

from app.api.admin.testing import resolve_judged_model_name

GIVEN = [
    "API Import - openai/o4-mini-2025-04-16 - 20250622_215702",
    "API Import - deepseek/deepseek-r1-0528:free - 20250622_215856",
    "openai_gpt-5",
    "x-ai_grok-4-fast",
]


def test_exact_name():
    assert resolve_judged_model_name("openai_gpt-5", GIVEN) == "openai_gpt-5"


def test_wrong_timestamp():
    assert resolve_judged_model_name("API Import - openai/o4-mini-2025-04-16 - 20250702_215702", GIVEN) == GIVEN[0]


def test_shortened_name():
    assert resolve_judged_model_name("deepseek/deepseek-r1-0528:free", GIVEN) == GIVEN[1]
    assert resolve_judged_model_name("x-ai/grok-4-fast", GIVEN) == "x-ai_grok-4-fast"


def test_unknown_or_ambiguous_name():
    assert resolve_judged_model_name("openai/gpt-4", GIVEN) is None
    assert resolve_judged_model_name("a/b", ["a_b", "API Import - a/b - 20250101_000000"]) is None
