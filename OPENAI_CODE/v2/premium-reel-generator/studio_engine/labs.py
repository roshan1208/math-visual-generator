from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw

from .config import StudioConfig
from .models import CameraMove, Emotion, NarrationBeat, OverlaySpec, Shot, StoryBlueprint, Transition, VisualSource
from .utils import atomic_json, ensure_dir
from .visuals import font, render_dynamic_frame, render_procedural_clip
from .voice import render_voice


def visual_lab(output_dir: Path, config: StudioConfig, render_clips: bool = False) -> Path:
    root=ensure_dir(output_dir)
    sources=[VisualSource.kinetic_type,VisualSource.motion_graphics,VisualSource.ui_mockup,VisualSource.split_screen]
    purposes=["hook","explain","demonstrate","compare","prove","reveal","pattern_interrupt","payoff"]
    grades=["cool_tech","warm_human","high_contrast","documentary","cinematic","clean"]
    overlays=["kinetic_word","diagram","callout","counter","progress","particles","spotlight","light_sweep"]
    shots=[]
    for idx in range(16):
        shot=Shot(
            id=f"lab-{idx+1:02d}",narration_id="lab",start=idx*2,end=(idx+1)*2,
            purpose=purposes[idx%len(purposes)],source=sources[idx%len(sources)],
            query=[
                "confidence is not evidence","prediction becomes a polished answer","missing context changes the result",
                "verify the key claim","signal separates from noise","a hidden layer is revealed","three checks prevent the mistake",
                "save this decision rule",
            ][idx%8],
            prompt="Premium editorial motion design with a single clear visual idea",
            template="dynamic-grammar",composition="9:16 editorial safe composition",
            camera=list(CameraMove)[idx%len(CameraMove)],transition_in=list(Transition)[idx%len(Transition)],
            transition_duration=.12,grade=grades[idx%len(grades)],
            overlays=[OverlaySpec(kind=overlays[idx%len(overlays)],text=["CERTAIN","EVIDENCE","97%","CHECK THE CLAIM"][idx%4],anchor=["center","top","right","bottom"][idx%4],intensity=.72)],
            sound_cue="none",critical=idx==0,
        )
        shots.append(shot)
    thumb_w,thumb_h=270,480; cols=4; rows=4; gutter=16; label_h=40
    sheet=Image.new("RGB",(cols*thumb_w+(cols+1)*gutter,rows*(thumb_h+label_h)+(rows+1)*gutter),(7,9,13))
    draw=ImageDraw.Draw(sheet); label_font=font(19,True)
    for idx,shot in enumerate(shots):
        image=render_dynamic_frame(shot,thumb_w,thumb_h,.52)
        row,col=divmod(idx,cols); x=gutter+col*(thumb_w+gutter); y=gutter+row*(thumb_h+label_h+gutter)
        sheet.paste(image,(x,y)); draw.text((x+5,y+thumb_h+7),f"{shot.id} · {shot.purpose}",font=label_font,fill=(235,239,246))
        if render_clips:
            render_procedural_clip(shot,root/f"{shot.id}.mp4",2.0,config,proxy=True)
    target=root/"visual_lab_contact_sheet.jpg"; sheet.save(target,quality=94)
    atomic_json(root/"visual_lab_plan.json",[s.model_dump(mode="json") for s in shots])
    return target


def voice_lab(output_dir: Path, config: StudioConfig) -> Path:
    beats=[]
    samples={
        Emotion.curious:"What changes when the answer sounds right, but the evidence is missing?",
        Emotion.intimate:"Here is the part almost nobody notices.",
        Emotion.urgent:"Stop—this one detail can reverse the entire conclusion.",
        Emotion.surprised:"And that is where the result flips completely.",
        Emotion.concerned:"Without context, confidence can become dangerously misleading.",
        Emotion.confident:"Now we can test the claim instead of trusting the tone.",
        Emotion.playful:"It is a clever trick, until you know where to look.",
        Emotion.inspiring:"A better question turns uncertainty into a useful decision.",
        Emotion.reflective:"Sometimes the quietest doubt is the most valuable signal.",
        Emotion.authoritative:"Verify the source, test the claim, and document the result.",
    }
    for idx,(emotion,text) in enumerate(samples.items()):
        beats.append(NarrationBeat(
            id=f"{idx+1:02d}-{emotion.value}",text=text,emotion=emotion,
            intensity=.48+idx*.045,pace=.92+(idx%4)*.045,pitch_semitones=((idx%3)-1)*.45,
            pause_after_ms=300,emphasis=text.split()[1:3],delivery_note=f"Demonstrate {emotion.value} delivery without caricature.",
        ))
    story=StoryBlueprint(
        topic="voice emotion calibration",title="Voice Emotion Calibration",audience="production team",
        promise="Review every supported emotional delivery",hook_type="challenge",
        visual_motif="audio calibration",palette_mood="neutral",narration=beats,claims=[],cta="Approve or adjust the voice profile.",
    )
    result=render_voice(story,ensure_dir(output_dir),config,dry_run=False)
    atomic_json(output_dir/"voice_lab_story.json",story)
    return result.path
