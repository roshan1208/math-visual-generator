from __future__ import annotations

from .models import Emotion, NarrationBeat, StoryBlueprint


def deterministic_story(topic: str, target_seconds: float = 24.0) -> StoryBlueprint:
    """A deterministic diagnostic story used only for dry-run and offline tests."""
    clean = topic.strip() or "Why confident AI answers can still be wrong"
    beats = [
        NarrationBeat(
            id="hook",
            text="The most dangerous AI answer is not the strange one. It is the one that sounds completely certain.",
            emotion=Emotion.urgent,
            intensity=0.82,
            pace=1.13,
            pitch_semitones=0.4,
            pause_after_ms=160,
            emphasis=["dangerous", "completely certain"],
            delivery_note="Start close and controlled, then land 'completely certain' with weight.",
        ),
        NarrationBeat(
            id="mechanism",
            text="A language model predicts the next convincing word. It does not automatically check whether the sentence is true.",
            emotion=Emotion.curious,
            intensity=0.58,
            pace=1.02,
            pause_after_ms=180,
            emphasis=["convincing", "true"],
            delivery_note="Explain clearly, with a small pause before the contrast.",
        ),
        NarrationBeat(
            id="reveal",
            text="So confidence can rise while accuracy falls—especially when the question has missing context.",
            emotion=Emotion.surprised,
            intensity=0.78,
            pace=0.95,
            pitch_semitones=0.7,
            pause_after_ms=240,
            emphasis=["confidence", "accuracy falls"],
            delivery_note="Reveal the reversal; slow down on the final phrase.",
        ),
        NarrationBeat(
            id="payoff",
            text="The fix is simple: ask for sources, test the key claim, and treat certainty as style—not evidence.",
            emotion=Emotion.confident,
            intensity=0.72,
            pace=0.98,
            pause_after_ms=220,
            emphasis=["sources", "not evidence"],
            delivery_note="Warm, practical, and decisive. Finish with a clean downward cadence.",
        ),
    ]
    return StoryBlueprint(
        topic=clean,
        title="Why AI Can Sound Certain and Still Be Wrong",
        audience="Curious non-technical viewers who use AI tools",
        promise="Understand the confidence trap and learn a three-step check.",
        hook_type="contradiction",
        visual_motif="A polished answer gradually reveals missing evidence beneath its surface.",
        palette_mood="dark editorial blue with warm evidence highlights",
        narration=beats,
        claims=[],
        cta="Save this before your next important AI-assisted decision.",
    )
