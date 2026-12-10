from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops

from studio_engine.alignment import proportional_alignment
from studio_engine.config import StudioConfig
from studio_engine.models import Emotion, NarrationBeat, StoryBlueprint
from studio_engine.planner import deterministic_edit_plan, validate_edit_quality
from studio_engine.sound_design import create_sfx_track
from studio_engine.story import deterministic_story
from studio_engine.visuals import render_dynamic_frame


def timed_story() -> StoryBlueprint:
    story=deterministic_story("test")
    cursor=0.0
    for beat in story.narration:
        beat.start=cursor
        beat.end=cursor+3.0
        cursor=beat.end+0.25
    return story


def test_word_alignment_preserves_authoritative_text():
    story=timed_story()
    words=proportional_alignment(story)
    expected=" ".join(beat.text for beat in story.narration).split()
    assert [w.word for w in words]==expected
    assert all(words[i].start<=words[i].end for i in range(len(words)))
    assert all(words[i].start>=words[i-1].end-1e-6 for i in range(1,len(words)))


def test_edit_plan_is_multishot_and_continuous():
    cfg=StudioConfig(mode="preview")
    story=timed_story()
    duration=story.narration[-1].end+0.30
    beats=[i*60/112 for i in range(100)]
    plan=deterministic_edit_plan(story,beats,duration,cfg)
    assert len(plan.shots)>=len(story.narration)*2
    assert plan.shots[0].start==0
    assert abs(plan.shots[-1].end-duration)<1e-6
    assert all(abs(plan.shots[i].start-plan.shots[i-1].end)<0.09 for i in range(1,len(plan.shots)))
    assert not validate_edit_quality(plan,cfg)


def test_dynamic_visual_changes_over_time():
    cfg=StudioConfig(mode="preview")
    story=timed_story(); plan=deterministic_edit_plan(story,[],13.0,cfg)
    shot=plan.shots[0]
    first=render_dynamic_frame(shot,270,480,.10)
    later=render_dynamic_frame(shot,270,480,.82)
    diff=ImageChops.difference(first,later)
    assert np.asarray(diff).mean()>2.0


def test_sfx_duration_matches_plan(tmp_path: Path):
    import soundfile as sf
    cfg=StudioConfig(mode="preview")
    story=timed_story(); plan=deterministic_edit_plan(story,[],13.0,cfg)
    target=create_sfx_track(plan,tmp_path/"sfx.wav")
    data,sr=sf.read(target)
    assert abs(len(data)/sr-plan.duration)<0.02


def test_no_dynamic_code_execution_in_studio_engine():
    root=Path(__file__).resolve().parents[1]/"studio_engine"
    violations=[]
    for path in root.glob("*.py"):
        tree=ast.parse(path.read_text(encoding="utf-8"),filename=str(path))
        for node in ast.walk(tree):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in {"exec","eval","compile"}:
                violations.append(f"{path.name}:{node.lineno}:{node.func.id}")
            if isinstance(node,ast.Call):
                for kw in node.keywords:
                    if kw.arg=="shell" and isinstance(kw.value,ast.Constant) and kw.value.value is True:
                        violations.append(f"{path.name}:{node.lineno}:shell=True")
    assert not violations
