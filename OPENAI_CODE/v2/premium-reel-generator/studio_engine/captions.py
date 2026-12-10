from __future__ import annotations

import math
import re
from dataclasses import dataclass
from pathlib import Path

from .alignment import WordTiming
from .config import StudioConfig
from .models import StoryBlueprint
from .utils import PipelineError, atomic_json, run, which
from .visuals import resolve_font


@dataclass(slots=True)
class CaptionPhrase:
    words: list[WordTiming]

    @property
    def start(self) -> float:
        return self.words[0].start

    @property
    def end(self) -> float:
        return self.words[-1].end

    @property
    def text(self) -> str:
        return " ".join(w.word for w in self.words)


def group_phrases(words: list[WordTiming], max_words: int = 6, max_chars: int = 34) -> list[CaptionPhrase]:
    phrases=[]
    current=[]
    for word in words:
        candidate=current+[word]
        text=" ".join(w.word for w in candidate)
        boundary=(
            bool(current) and (
                len(candidate)>max_words or len(text)>max_chars or
                current[-1].word.endswith((".","!","?",";",":","—")) or
                word.narration_id!=current[-1].narration_id
            )
        )
        if boundary:
            phrases.append(CaptionPhrase(current))
            current=[word]
        else:
            current=candidate
        if current and current[-1].word.endswith((".","!","?")):
            phrases.append(CaptionPhrase(current)); current=[]
    if current:
        phrases.append(CaptionPhrase(current))
    return phrases


def _ass_time(seconds: float) -> str:
    centiseconds=max(0,int(round(seconds*100)))
    h, rem=divmod(centiseconds,360000)
    m, rem=divmod(rem,6000)
    s, cs=divmod(rem,100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _escape(text: str) -> str:
    return text.replace("\\","\\\\").replace("{","\\{").replace("}","\\}")


def create_ass(
    story: StoryBlueprint,
    words: list[WordTiming],
    target: Path,
    config: StudioConfig,
) -> tuple[Path,list[CaptionPhrase]]:
    phrases=group_phrases(words)
    font_name=Path(resolve_font(True)).stem
    size=max(config.quality.minimum_caption_font_px,64)
    outline=4
    margin_v=340
    header=f"""[Script Info]
ScriptType: v4.00+
PlayResX: {config.video.width}
PlayResY: {config.video.height}
ScaledBorderAndShadow: yes
WrapStyle: 0
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,{font_name},{size},&H00FFFFFF,&H00F2D64B,&HCC05070D,&H78000000,-1,0,0,0,100,100,0,0,1,{outline},1,2,72,72,{margin_v},1
Style: Punch,{font_name},112,&H00FFFFFF,&H004BE6F2,&HE605070D,&H50000000,-1,0,0,0,100,100,1,0,1,5,1,5,80,80,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events=[]
    punch_count=0
    for phrase in phrases:
        tags=[r"{\fad(70,75)\blur0.35\t(0,110,\fscx104\fscy104)}"]
        for word in phrase.words:
            duration=max(6,int(round((word.end-word.start)*100)))
            color=r"{\c&H4BE6F2&}" if word.emphasis else ""
            tags.append(f"{{\\kf{duration}}}{color}{_escape(word.word)}")
        line=" ".join(tags)
        events.append(f"Dialogue: 0,{_ass_time(phrase.start)},{_ass_time(phrase.end)},Caption,,0,0,0,,{line}")
        emphasized=[w for w in phrase.words if w.emphasis]
        if emphasized and punch_count<3 and phrase.end-phrase.start>=0.55:
            # A short central punch is reserved for the highest-value emotional beats.
            word=max(emphasized,key=lambda w:len(w.word))
            start=max(phrase.start,word.start-0.04)
            end=min(phrase.end,word.end+0.20)
            # Seated between the graphic and the caption band. At the old y=770 the
            # punch landed on top of the kinetic-type headline, which the visual
            # layer draws at the same height.
            punch_x=config.video.width//2
            punch_y=int(config.video.height*0.63)
            punch=(
                r"{\an5\pos("+f"{punch_x},{punch_y}"+r")\fad(45,90)\fscx82\fscy82"
                r"\t(0,110,\fscx112\fscy112)\t(110,210,\fscx100\fscy100)}"
            )+_escape(word.word.upper())
            events.append(f"Dialogue: 1,{_ass_time(start)},{_ass_time(end)},Punch,,0,0,0,,{punch}")
            punch_count+=1
    target.write_text(header+"\n".join(events)+"\n",encoding="utf-8")
    atomic_json(target.with_suffix(".json"),{
        "phrases":[{"start":p.start,"end":p.end,"text":p.text,"words":[{"word":w.word,"start":w.start,"end":w.end,"narration_id":w.narration_id,"emphasis":w.emphasis} for w in p.words]} for p in phrases],
        "minimum_font_px":size,"punch_count":punch_count,
    })
    return target,phrases


def burn_captions(picture: Path, ass_path: Path, target: Path, config: StudioConfig) -> Path:
    ffmpeg=which("ffmpeg")
    if not ffmpeg:
        raise PipelineError("ffmpeg is required")
    # Run in the ASS directory so Windows drive-letter escaping cannot break the filter.
    run([
        ffmpeg,"-y","-i",str(picture.resolve()),"-vf",f"subtitles={ass_path.name}",
        "-an","-c:v","libx264","-preset","slow","-crf","15","-maxrate",config.video.video_bitrate,
        "-bufsize","24M","-pix_fmt","yuv420p","-movflags","+faststart",str(target.resolve()),
    ],cwd=ass_path.parent,timeout=1800)
    return target
