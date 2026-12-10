from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

from .claude_director import ClaudeDirector
from .config import StudioConfig
from .voice import available_voice_providers
from .utils import run, which


def _licensed_music(config: StudioConfig) -> bool:
    root=Path(config.music.directory)
    extensions={".wav",".mp3",".m4a",".flac",".aac",".ogg"}
    for media in root.glob("**/*"):
        if media.suffix.lower() not in extensions:
            continue
        if media.with_suffix(media.suffix+config.music.sidecar_suffix).exists() or media.with_suffix(config.music.sidecar_suffix).exists():
            return True
    return False


def doctor(config: StudioConfig) -> int:
    rows=[]
    for binary,required in (("ffmpeg",True),("ffprobe",True),("claude",config.studio_mode and config.claude.enabled)):
        path=which(binary)
        rows.append(("OK" if path else "MISSING",binary,"required" if required else "optional",path or "not found on PATH"))
    modules=(("pydantic",True),("yaml",True),("PIL",True),("numpy",True),("soundfile",True),("edge_tts",False),("chatterbox",False),("faster_whisper",False))
    for module,required in modules:
        exists=importlib.util.find_spec(module) is not None
        rows.append(("OK" if exists else "MISSING",module,"required" if required else "optional","installed" if exists else "not installed"))
    director=ClaudeDirector(config)
    if director.executable:
        try:
            auth=run([director.executable,"auth","status"],timeout=30,check=False)
            authenticated=auth.returncode==0
        except Exception:
            authenticated=False
        rows.append(("OK" if authenticated else "WARN","claude_auth","studio","authenticated" if authenticated else "could not confirm authentication"))
    voices=available_voice_providers()
    allowed=config.voice.studio_allowed_providers
    expressive=any(voices.get(name,False) for name in allowed) if allowed else (voices.get("chatterbox",False) or voices.get("edge_tts",False))
    rows.append(("OK" if expressive else "WARN","expressive_voice","studio",f"approved provider available: {allowed}" if expressive else f"install an approved provider: {allowed}"))
    music=_licensed_music(config)
    rows.append(("OK" if music else "WARN","licensed_music","studio","license sidecar found" if music else f"add a track and sidecar under {config.music.directory}"))
    pexels=bool(os.getenv("PEXELS_API_KEY"))
    rows.append(("OK" if pexels else "WARN","PEXELS_API_KEY","recommended","configured" if pexels else "not configured; Claude must avoid Pexels sources"))
    width=max(len(r[1]) for r in rows)+2
    for status,name,level,detail in rows:
        print(f"{status:<7} {name:<{width}} {level:<11} {detail}")
    required_missing=[r for r in rows if r[0]=="MISSING" and r[2]=="required"]
    return 1 if required_missing else 0
