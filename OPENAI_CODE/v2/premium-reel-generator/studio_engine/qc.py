from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

from .captions import CaptionPhrase
from .config import StudioConfig
from .models import ClaudeVisualReview, EditPlan, MetricResult, QCReport, VisualSource
from .planner import beat_alignment_score
from .utils import PipelineError, atomic_json, evenly_spaced, ensure_dir, ffprobe, media_duration, run, which
from .visuals import font


def _extract_frames(video: Path, root: Path, times: list[float]) -> list[Path]:
    ffmpeg = which("ffmpeg")
    if not ffmpeg:
        raise PipelineError("ffmpeg is required")
    paths=[]
    for idx,timestamp in enumerate(times):
        target=root/f"frame-{idx:03d}.jpg"
        run([
            ffmpeg,"-y","-ss",f"{timestamp:.3f}","-i",str(video),"-frames:v","1",
            "-vf","scale=360:640:force_original_aspect_ratio=increase,crop=360:640",
            "-q:v","2",str(target),
        ])
        paths.append(target)
    return paths


def _frame_metrics(paths: list[Path]) -> dict[str,float]:
    arrays=[]
    hashes=[]
    lumas=[]
    edges=[]
    for path in paths:
        image=Image.open(path).convert("L")
        arr=np.asarray(image,dtype=np.float32)
        arrays.append(arr)
        lumas.append(float(arr.mean()))
        gx=np.abs(np.diff(arr,axis=1)).mean()
        gy=np.abs(np.diff(arr,axis=0)).mean()
        edges.append(float((gx+gy)/(2*255)))
        small=np.asarray(image.resize((16,16),Image.Resampling.LANCZOS),dtype=np.float32)
        hashes.append(tuple((small>small.mean()).flatten().tolist()))
    motion=[]
    for a,b in zip(arrays,arrays[1:]):
        motion.append(float(np.mean(np.abs(a-b))/255))
    duplicates=0
    for left,right in zip(hashes,hashes[1:]):
        distance=sum(a!=b for a,b in zip(left,right))/len(left)
        if distance<0.035:
            duplicates+=1
    return {
        "mean_luma":float(np.mean(lumas)) if lumas else 0,
        "minimum_luma":float(np.min(lumas)) if lumas else 0,
        "maximum_luma":float(np.max(lumas)) if lumas else 0,
        "edge_density":float(np.mean(edges)) if edges else 0,
        "motion_score":float(np.mean(motion)) if motion else 0,
        "duplicate_frame_ratio":duplicates/max(1,len(hashes)-1),
    }


def create_contact_sheet(paths: list[Path], times: list[float], target: Path) -> Path:
    thumb_w,thumb_h=270,480
    cols=4; rows=math.ceil(len(paths)/cols)
    gutter=14; label=34
    sheet=Image.new("RGB",(cols*thumb_w+(cols+1)*gutter,rows*(thumb_h+label)+(rows+1)*gutter),(7,9,13))
    draw=ImageDraw.Draw(sheet); f=font(18,True)
    for idx,(path,timestamp) in enumerate(zip(paths,times)):
        frame=Image.open(path).convert("RGB").resize((thumb_w,thumb_h),Image.Resampling.LANCZOS)
        row,col=divmod(idx,cols); x=gutter+col*(thumb_w+gutter); y=gutter+row*(thumb_h+label+gutter)
        sheet.paste(frame,(x,y)); draw.text((x+6,y+thumb_h+6),f"{timestamp:05.2f}s",font=f,fill=(230,234,241))
    sheet.save(target,quality=94)
    return target


def _loudness(video: Path) -> dict[str,float|None]:
    ffmpeg=which("ffmpeg")
    if not ffmpeg:
        return {"integrated_lufs":None,"true_peak_db":None}
    proc=run([ffmpeg,"-hide_banner","-nostats","-i",str(video),"-filter_complex","ebur128=peak=true","-f","null","-"],check=False)
    text=(proc.stderr or "")+(proc.stdout or "")
    # Use the final summary values.
    i_matches=re.findall(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS",text)
    p_matches=re.findall(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS",text)
    return {
        "integrated_lufs":float(i_matches[-1]) if i_matches else None,
        "true_peak_db":float(p_matches[-1]) if p_matches else None,
    }


def _silence(video: Path) -> float:
    ffmpeg=which("ffmpeg")
    if not ffmpeg:
        return 0.0
    proc=run([ffmpeg,"-hide_banner","-i",str(video),"-af","silencedetect=noise=-42dB:d=0.18","-f","null","-"],check=False)
    text=(proc.stderr or "")+(proc.stdout or "")
    durations=[float(v) for v in re.findall(r"silence_duration:\s*([0-9.]+)",text)]
    return max(durations,default=0.0)


def run_qc(
    final_video: Path,
    plan: EditPlan,
    beat_times: list[float],
    phrases: list[CaptionPhrase],
    asset_manifest: list[dict[str,Any]],
    output_dir: Path,
    config: StudioConfig,
    *,
    voice_provider: str,
    emotion_variance: float,
    claude_review: ClaudeVisualReview | None = None,
) -> tuple[QCReport,Path,Path]:
    root=ensure_dir(output_dir/"qa")
    duration=media_duration(final_video)
    times=evenly_spaced(duration,config.video.contact_sheet_samples,margin=0.025)
    paths=_extract_frames(final_video,root,times)
    frame_data=_frame_metrics(paths)
    contact=create_contact_sheet(paths,times,root/"final_contact_sheet.jpg")
    info=ffprobe(final_video)
    vstream=next((s for s in info.get("streams",[]) if s.get("codec_type")=="video"),{})
    astream=next((s for s in info.get("streams",[]) if s.get("codec_type")=="audio"),{})
    loud=_loudness(final_video); max_silence=_silence(final_video)
    alignment=beat_alignment_score(plan,beat_times,config.edit.beat_snap_tolerance)
    source_types={s.source.value for s in plan.shots}
    stock_ratio=sum(s.source in {VisualSource.pexels_video,VisualSource.pexels_photo} for s in plan.shots)/max(1,len(plan.shots))
    licensed_assets=all(a.get("license_name") for a in asset_manifest)
    metrics=[]
    def add(name,value,passed,threshold="",detail=""):
        metrics.append(MetricResult(name=name,value=value,threshold=threshold,passed=bool(passed),detail=detail))
    add("width",int(vstream.get("width",0) or 0),int(vstream.get("width",0) or 0)==config.video.width,str(config.video.width))
    add("height",int(vstream.get("height",0) or 0),int(vstream.get("height",0) or 0)==config.video.height,str(config.video.height))
    add("duration",round(duration,3),abs(duration-plan.duration)<=0.08,f"±0.08s of {plan.duration:.3f}")
    add("audio_present",bool(astream),bool(astream),"true")
    add("motion_score",round(frame_data["motion_score"],4),frame_data["motion_score"]>=config.quality.minimum_motion_score,f">={config.quality.minimum_motion_score}")
    add("duplicate_frame_ratio",round(frame_data["duplicate_frame_ratio"],4),frame_data["duplicate_frame_ratio"]<=config.quality.maximum_duplicate_frame_ratio,f"<={config.quality.maximum_duplicate_frame_ratio}")
    add("mean_luma",round(frame_data["mean_luma"],2),config.quality.minimum_mean_luma<=frame_data["mean_luma"]<=config.quality.maximum_mean_luma,f"{config.quality.minimum_mean_luma}-{config.quality.maximum_mean_luma}")
    add("edge_density",round(frame_data["edge_density"],4),frame_data["edge_density"]>=config.quality.minimum_edge_density,f">={config.quality.minimum_edge_density}")
    add("beat_alignment",round(alignment,3),alignment>=config.quality.minimum_beat_alignment,f">={config.quality.minimum_beat_alignment}")
    add("visual_source_types",len(source_types),len(source_types)>=config.edit.min_visual_source_types,f">={config.edit.min_visual_source_types}",", ".join(sorted(source_types)))
    add("stock_ratio",round(stock_ratio,3),stock_ratio<=config.edit.max_stock_ratio,f"<={config.edit.max_stock_ratio}")
    add("licensed_external_assets",licensed_assets,licensed_assets,"true")
    add("caption_phrase_count",len(phrases),len(phrases)>=3,">=3")
    add("voice_provider",voice_provider,voice_provider!="diagnostic_tone" or not config.studio_mode,"expressive provider in studio")
    add("emotion_variance",round(emotion_variance,4),emotion_variance>=config.voice.min_emotion_variance or not config.studio_mode,f">={config.voice.min_emotion_variance}")
    if loud["integrated_lufs"] is not None:
        add("integrated_lufs",loud["integrated_lufs"],abs(float(loud["integrated_lufs"])-config.voice.target_lufs)<=1.2,f"{config.voice.target_lufs}±1.2")
    else:
        add("integrated_lufs","unavailable",False,"measured")
    if loud["true_peak_db"] is not None:
        add("true_peak_db",loud["true_peak_db"],float(loud["true_peak_db"])<=config.voice.true_peak_db+0.3,f"<={config.voice.true_peak_db+0.3}")
    else:
        add("true_peak_db","unavailable",False,"measured")
    add("maximum_silence",round(max_silence,3),max_silence<=config.voice.max_silence_seconds,f"<={config.voice.max_silence_seconds}s")
    if claude_review:
        add("claude_visual_score",claude_review.overall_score,claude_review.overall_score>=config.quality.minimum_claude_visual_score,f">={config.quality.minimum_claude_visual_score}")
        add("claude_verdict",claude_review.verdict,claude_review.verdict=="pass","pass")
    # Every metric carries its value and threshold; a bare name tells the operator nothing.
    blockers=[
        f"{m.name}: measured {m.value}, required {m.threshold}" + (f" ({m.detail})" if m.detail else "")
        for m in metrics if not m.passed
    ]
    if claude_review:
        blockers.extend(claude_review.blocking_issues)
    report=QCReport(passed=not blockers,studio_mode=config.studio_mode,metrics=metrics,blockers=sorted(set(blockers)),warnings=[],claude_review=claude_review)
    report_path=root/"qc_report.json"; atomic_json(report_path,report)
    atomic_json(root/"visual_metrics.json",frame_data|{"sample_times":times})
    return report,contact,report_path
