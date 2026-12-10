from __future__ import annotations

import json

import pytest
from pydantic import ValidationError

from reel_generator.script_gen import (
    HeroAction,
    HeroElement,
    HeroScene,
    Script,
    _schema_example,
    _template_script,
    load_script,
    save_script,
)


def test_schema_example_is_complete_and_valid() -> None:
    script = Script.model_validate(_schema_example())
    assert 7 <= len(script.scenes) <= 10
    assert 45 <= script.total_duration_seconds <= 55
    assert script.scenes[0].beat == "hook"
    assert script.scenes[-1].beat == "cta"


def test_hero_dsl_rejects_out_of_bounds_coordinates() -> None:
    with pytest.raises(ValidationError):
        HeroElement(id="bad", type="dot", x=12.0, y=0.0)


def test_hero_dsl_rejects_unknown_action_target() -> None:
    with pytest.raises(ValidationError):
        HeroScene(
            elements=[HeroElement(id="known", type="dot")],
            actions=[HeroAction(type="fade_in", targets=["missing"])],
        )


def test_legacy_custom_manim_is_discarded_and_not_saved(config, tmp_path) -> None:
    script = _template_script(config)
    payload = script.model_dump(mode="json")
    payload["scenes"][1]["custom_manim"] = "import os; os.remove('anything')"
    source = tmp_path / "legacy.json"
    source.write_text(json.dumps(payload), encoding="utf-8")

    loaded = load_script(source)
    assert loaded.scenes[1].custom_manim is None
    saved = save_script(loaded, "safe", tmp_path)
    assert "custom_manim" not in saved.read_text(encoding="utf-8")


def test_youtube_title_limit_is_enforced(config) -> None:
    payload = _template_script(config).model_dump(mode="json")
    payload["youtube_title"] = "x" * 101
    with pytest.raises(ValidationError):
        Script.model_validate(payload)


def test_claude_output_schema_excludes_legacy_executable_field() -> None:
    from reel_generator.script_gen import Script, _safe_model_schema

    schema_text = __import__("json").dumps(_safe_model_schema(Script))
    assert "custom_manim" not in schema_text
