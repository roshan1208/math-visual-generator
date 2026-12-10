from __future__ import annotations

import importlib.util
import io
import json
import math
import mimetypes
import os
import random
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from .config import StudioConfig
from .models import AssetRecord, EditPlan, Shot, VisualSource
from .utils import PipelineError, QualityGateError, atomic_json, ensure_dir, ffprobe, inject_truststore, media_duration, read_json, run, sha256, which


PEXELS_VIDEO_API = "https://api.pexels.com/videos/search"
PEXELS_PHOTO_API = "https://api.pexels.com/v1/search"
# Pexels sits behind Cloudflare, which rejects urllib's default Python-urllib/x.y
# agent with "error code: 1010" before the request reaches the API.
USER_AGENT = "PremiumReelGenerator/4.0"


class VisionSemanticRanker:
    def __init__(self, model_name: str, required: bool = False):
        self.model_name = model_name
        self.required = required
        self.model = None
        self.processor = None
        self.device = "cpu"

    def available(self) -> bool:
        return importlib.util.find_spec("torch") is not None and importlib.util.find_spec("transformers") is not None

    @staticmethod
    def load_image(url: str) -> Image.Image | None:
        if not url:
            return None
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=25) as response:  # noqa: S310
                return Image.open(io.BytesIO(response.read())).convert("RGB")
        except Exception:
            return None

    def _load(self) -> None:
        if self.model is not None:
            return
        if not self.available():
            if self.required:
                raise QualityGateError("Studio stock selection requires torch + transformers for local SigLIP ranking")
            return
        try:
            import torch  # type: ignore
            from transformers import AutoModel, AutoProcessor  # type: ignore
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.processor = AutoProcessor.from_pretrained(self.model_name)
            self.model = AutoModel.from_pretrained(self.model_name).to(self.device).eval()
        except Exception as exc:
            if self.required:
                raise QualityGateError(f"Could not load semantic image ranker {self.model_name}: {exc}") from exc
            self.model = None
            self.processor = None

    def score(self, query: str, images: list[Image.Image | None]) -> list[float]:
        self._load()
        if self.model is None or self.processor is None:
            return [0.5 if image is not None else 0.0 for image in images]
        valid=[(idx,image) for idx,image in enumerate(images) if image is not None]
        scores=[0.0]*len(images)
        if not valid:
            return scores
        import torch  # type: ignore
        inputs=self.processor(text=[query],images=[image for _,image in valid],padding="max_length",return_tensors="pt")
        inputs={k:v.to(self.device) if hasattr(v,"to") else v for k,v in inputs.items()}
        with torch.no_grad():
            outputs=self.model(**inputs)
        logits=getattr(outputs,"logits_per_image",None)
        if logits is None:
            return [0.5 if image is not None else 0.0 for image in images]
        values=torch.sigmoid(logits.reshape(-1)).detach().cpu().tolist()
        for (idx,_),value in zip(valid,values):
            scores[idx]=float(max(0.0,min(1.0,value)))
        return scores


def _image_focal_point(image: Image.Image) -> tuple[float,float]:
    rgb=image.convert("RGB")
    # Prefer detected faces when OpenCV is available. This protects eyes and expressions
    # from a blind center crop without making OpenCV a required dependency.
    if importlib.util.find_spec("cv2") is not None:
        try:
            import cv2  # type: ignore
            arr=np.asarray(rgb)[:,:,::-1]
            gray=cv2.cvtColor(arr,cv2.COLOR_BGR2GRAY)
            cascade_path=Path(cv2.data.haarcascades)/"haarcascade_frontalface_default.xml"
            cascade=cv2.CascadeClassifier(str(cascade_path))
            faces=cascade.detectMultiScale(gray,scaleFactor=1.1,minNeighbors=5,minSize=(40,40))
            if len(faces):
                weights=np.array([w*h for x,y,w,h in faces],dtype=float)
                centers=np.array([[x+w/2,y+h*0.44] for x,y,w,h in faces],dtype=float)
                center=np.average(centers,axis=0,weights=weights)
                return float(center[0]/rgb.width),float(center[1]/rgb.height)
        except Exception:
            pass
    # Contrast/edge saliency fallback with a center prior.
    small=np.asarray(rgb.resize((180,max(120,int(180*rgb.height/rgb.width))),Image.Resampling.LANCZOS).convert("L"),dtype=np.float32)
    gx=np.pad(np.abs(np.diff(small,axis=1)),((0,0),(0,1)))
    gy=np.pad(np.abs(np.diff(small,axis=0)),((0,1),(0,0)))
    sal=gx+gy
    yy,xx=np.mgrid[0:sal.shape[0],0:sal.shape[1]]
    prior=np.exp(-(((xx/sal.shape[1]-.5)/.46)**2+((yy/sal.shape[0]-.42)/.48)**2))
    sal=(sal+1e-3)*(.40+.60*prior)
    total=float(sal.sum())
    if total<=0:
        return .5,.45
    return float((sal*xx).sum()/total/sal.shape[1]),float((sal*yy).sum()/total/sal.shape[0])


def _asset_focal_point(path: Path, duration: float=0.0) -> tuple[float,float]:
    if path.suffix.lower() in {".jpg",".jpeg",".png",".webp"}:
        with Image.open(path) as image:
            return _image_focal_point(image)
    ffmpeg=which("ffmpeg")
    if not ffmpeg:
        return .5,.45
    with tempfile.TemporaryDirectory(prefix="focal-") as tmp:
        frame=Path(tmp)/"frame.jpg"
        timestamp=max(.05,min(duration*.42,max(.05,duration-.1)))
        try:
            run([ffmpeg,"-y","-ss",f"{timestamp:.3f}","-i",str(path),"-frames:v","1","-vf","scale=640:-2",str(frame)])
            with Image.open(frame) as image:
                return _image_focal_point(image)
        except Exception:
            return .5,.45


@dataclass(slots=True)
class AssetBundle:
    records: list[AssetRecord]
    by_shot: dict[str, AssetRecord]


class PexelsClient:
    def __init__(self, api_key: str, cache_dir: Path, candidates: int = 24, *, semantic_model: str, require_ranker: bool):
        self.api_key = api_key.strip()
        self.cache_dir = ensure_dir(cache_dir)
        self.candidates = candidates
        self.ranker = VisionSemanticRanker(semantic_model, required=require_ranker)

    def _json(self, url: str) -> dict[str, Any]:
        request = urllib.request.Request(url, headers={"Authorization": self.api_key, "User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.URLError as exc:
            raise PipelineError(f"Pexels request failed: {exc}") from exc

    @staticmethod
    def _keywords(text: str) -> set[str]:
        stop = {"the", "and", "for", "with", "into", "from", "that", "this", "vertical", "video"}
        return {w.lower().strip(".,:;!?()[]") for w in text.split() if len(w) > 3 and w.lower() not in stop}

    def _semantic_proxy(self, query: str, candidate_text: str) -> float:
        a, b = self._keywords(query), self._keywords(candidate_text)
        if not a:
            return 0.5
        overlap = len(a & b) / max(1, len(a))
        return min(1.0, 0.35 + overlap * 1.5)

    def search_video(self, shot: Shot, used_ids: set[str]) -> dict[str, Any] | None:
        params = urllib.parse.urlencode({
            "query": shot.query,
            "orientation": "portrait",
            "size": "medium",
            "per_page": self.candidates,
        })
        payload = self._json(f"{PEXELS_VIDEO_API}?{params}")
        scored: list[tuple[float, dict[str, Any], dict[str, Any]]] = []
        for item in payload.get("videos", []):
            item_id = str(item.get("id", ""))
            if not item_id or item_id in used_ids:
                continue
            duration = float(item.get("duration", 0) or 0)
            for file in item.get("video_files", []):
                width, height = int(file.get("width", 0) or 0), int(file.get("height", 0) or 0)
                if not width or not height or height <= width:
                    continue
                fps = float(file.get("fps", 0) or 0)
                resolution = min(1.0, height / 1920)
                duration_fit = min(1.0, duration / max(0.5, shot.end - shot.start))
                fps_score = min(1.0, fps / 30) if fps else 0.65
                tech = 0.52 * resolution + 0.25 * fps_score + 0.23 * duration_fit
                candidate_text = f"{item.get('url','')} {item.get('user',{}).get('name','')}"
                sem = self._semantic_proxy(shot.query, candidate_text)
                score = sem * 0.58 + tech * 0.42
                scored.append((score, item, file))
        if not scored:
            return None
        shortlist=sorted(scored,key=lambda x:x[0],reverse=True)[:12]
        images=[self.ranker.load_image(candidate[1].get("image","")) for candidate in shortlist]
        vision=self.ranker.score(shot.query,images)
        reranked=[]
        for base,candidate,vscore in zip(shortlist,shortlist,vision):
            base_score,item,file=base
            reranked.append((base_score*.48+vscore*.52,item,file))
        _, item, file = max(reranked, key=lambda x: x[0])
        return {"item": item, "file": file}

    def search_photo(self, shot: Shot, used_ids: set[str]) -> dict[str, Any] | None:
        params = urllib.parse.urlencode({
            "query": shot.query,
            "orientation": "portrait",
            "size": "large",
            "per_page": self.candidates,
        })
        payload = self._json(f"{PEXELS_PHOTO_API}?{params}")
        scored = []
        for item in payload.get("photos", []):
            item_id = str(item.get("id", ""))
            if not item_id or item_id in used_ids:
                continue
            width, height = int(item.get("width", 0) or 0), int(item.get("height", 0) or 0)
            if not width or not height:
                continue
            orientation = 1.0 if height > width else 0.55
            resolution = min(1.0, max(width / 1080, height / 1920))
            sem = self._semantic_proxy(shot.query, f"{item.get('alt','')} {item.get('url','')}")
            score = 0.56 * sem + 0.24 * orientation + 0.20 * resolution
            scored.append((score, item))
        if not scored:
            return None
        shortlist=sorted(scored,key=lambda x:x[0],reverse=True)[:12]
        images=[self.ranker.load_image((item.get("src") or {}).get("medium","")) for _,item in shortlist]
        vision=self.ranker.score(shot.query,images)
        reranked=[(base*.48+vscore*.52,item) for (base,item),vscore in zip(shortlist,vision)]
        return max(reranked,key=lambda x:x[0])[1]

    def download(self, url: str, target: Path) -> None:
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=90) as response:  # noqa: S310
                target.write_bytes(response.read())
        except urllib.error.URLError as exc:
            raise PipelineError(f"Asset download failed: {exc}") from exc


class ComfyUIClient:
    """Generic ComfyUI adapter using tokenized API workflow JSON.

    The workflow can use these string tokens anywhere in its JSON:
    __PROMPT__, __NEGATIVE__, __SEED__, __WIDTH__, __HEIGHT__, __FRAMES__.
    """

    def __init__(self, base_url: str):
        self.base = base_url.rstrip("/")

    def available(self) -> bool:
        try:
            with urllib.request.urlopen(f"{self.base}/system_stats", timeout=2):  # noqa: S310
                return True
        except Exception:
            return False

    @staticmethod
    def _replace(value: Any, tokens: dict[str, Any]) -> Any:
        if isinstance(value, dict):
            return {k: ComfyUIClient._replace(v, tokens) for k, v in value.items()}
        if isinstance(value, list):
            return [ComfyUIClient._replace(v, tokens) for v in value]
        if isinstance(value, str):
            if value in tokens:
                return tokens[value]
            result = value
            for key, replacement in tokens.items():
                result = result.replace(key, str(replacement))
            return result
        return value

    def generate(self, workflow_path: Path, shot: Shot, target_dir: Path, width: int, height: int, fps: int) -> Path:
        if not workflow_path.exists():
            raise PipelineError(f"ComfyUI workflow is missing: {workflow_path}")
        workflow = read_json(workflow_path)
        seed = abs(hash((shot.id, shot.prompt))) % 2_147_483_647
        frames = max(1, int((shot.end - shot.start) * fps))
        tokens = {
            "__PROMPT__": shot.prompt or shot.query,
            "__NEGATIVE__": "text, watermark, logo, distorted anatomy, duplicate subject, low resolution",
            "__SEED__": seed,
            "__WIDTH__": width,
            "__HEIGHT__": height,
            "__FRAMES__": frames,
        }
        workflow = self._replace(workflow, tokens)
        request_body = json.dumps({"prompt": workflow, "client_id": str(uuid.uuid4())}).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base}/prompt", data=request_body, headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(request, timeout=30) as response:  # noqa: S310
            prompt_id = json.loads(response.read().decode("utf-8"))["prompt_id"]
        deadline = time.time() + 1800
        outputs: list[dict[str, Any]] = []
        while time.time() < deadline:
            with urllib.request.urlopen(f"{self.base}/history/{prompt_id}", timeout=30) as response:  # noqa: S310
                history = json.loads(response.read().decode("utf-8"))
            job = history.get(prompt_id)
            if job:
                for node in (job.get("outputs") or {}).values():
                    outputs.extend(node.get("images", []))
                    outputs.extend(node.get("gifs", []))
                if outputs:
                    break
            time.sleep(1.2)
        if not outputs:
            raise PipelineError("ComfyUI generation timed out or produced no output")
        output = outputs[0]
        params = urllib.parse.urlencode({
            "filename": output["filename"],
            "subfolder": output.get("subfolder", ""),
            "type": output.get("type", "output"),
        })
        extension = Path(output["filename"]).suffix or ".png"
        target = target_dir / f"{shot.id}{extension}"
        with urllib.request.urlopen(f"{self.base}/view?{params}", timeout=120) as response:  # noqa: S310
            target.write_bytes(response.read())
        return target


def _technical_record(path: Path) -> tuple[int, int, float, float, float]:
    if path.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
        with Image.open(path) as image:
            width, height = image.size
        tech = min(1.0, min(width / 1080, height / 1920) * 0.82 + (0.18 if height > width else 0.05))
        return width, height, 0.0, 0.0, tech
    info = ffprobe(path)
    stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    width, height = int(stream.get("width", 0) or 0), int(stream.get("height", 0) or 0)
    fps_text = stream.get("avg_frame_rate", "0/1")
    try:
        a, b = fps_text.split("/")
        fps = float(a) / max(1, float(b))
    except Exception:
        fps = 0.0
    duration = media_duration(path)
    resolution = min(1.0, min(width / 1080, height / 1920))
    tech = 0.55 * resolution + 0.25 * min(1.0, fps / 30) + 0.20 * min(1.0, duration / 2.0)
    return width, height, duration, fps, max(0.0, min(1.0, tech))


def acquire_assets(plan: EditPlan, output_dir: Path, config: StudioConfig, *, dry_run: bool = False) -> AssetBundle:
    inject_truststore()
    root = ensure_dir(output_dir / "assets")
    cache = ensure_dir(config.assets.cache_dir)
    pexels_key = os.getenv("PEXELS_API_KEY", "").strip()
    pexels = PexelsClient(
        pexels_key, cache, config.assets.pexels_candidates,
        semantic_model=config.assets.semantic_model,
        require_ranker=config.studio_mode and config.assets.require_semantic_ranker_in_studio,
    ) if pexels_key else None
    comfy = ComfyUIClient(config.assets.comfyui_url)
    comfy_available = comfy.available() if config.assets.allow_generated and not dry_run else False
    used_external_ids: set[str] = set()
    records: list[AssetRecord] = []
    by_shot: dict[str, AssetRecord] = {}

    for shot in plan.shots:
        if shot.source in {
            VisualSource.motion_graphics, VisualSource.kinetic_type, VisualSource.ui_mockup,
            VisualSource.split_screen, VisualSource.manim,
        }:
            continue
        selected: Path | None = None
        metadata: dict[str, Any] = {}
        if shot.source == VisualSource.pexels_video:
            if not pexels:
                if config.studio_mode:
                    raise QualityGateError(f"{shot.id} requires Pexels video but PEXELS_API_KEY is missing")
                continue
            try:
                result = pexels.search_video(shot, used_external_ids)
                if result:
                    item, file = result["item"], result["file"]
                    external_id = str(item["id"])
                    used_external_ids.add(external_id)
                    extension = mimetypes.guess_extension(file.get("file_type", "")) or ".mp4"
                    selected = root / f"{shot.id}-pexels-{external_id}{extension}"
                    pexels.download(file["link"], selected)
                    metadata = {
                        "external_id": external_id,
                        "source_url": item.get("url", ""),
                        "creator": (item.get("user") or {}).get("name", ""),
                        "license_name": "Pexels License",
                        "license_url": "https://www.pexels.com/license/",
                    }
            except PipelineError as exc:
                # Studio must not silently drop a planned stock shot; preview falls
                # back to the procedural renderer so one API hiccup cannot discard
                # an entire run's script, voice and research.
                if config.studio_mode:
                    raise
                print(f"  asset warning: {shot.id} Pexels video unavailable ({exc}); using procedural fallback")
                continue
        elif shot.source == VisualSource.pexels_photo:
            if not pexels:
                if config.studio_mode:
                    raise QualityGateError(f"{shot.id} requires Pexels photo but PEXELS_API_KEY is missing")
                continue
            try:
                item = pexels.search_photo(shot, used_external_ids)
                if item:
                    external_id = str(item["id"])
                    used_external_ids.add(external_id)
                    selected = root / f"{shot.id}-pexels-{external_id}.jpg"
                    pexels.download((item.get("src") or {}).get("large2x") or (item.get("src") or {}).get("portrait"), selected)
                    metadata = {
                        "external_id": external_id,
                        "source_url": item.get("url", ""),
                        "creator": item.get("photographer", ""),
                        "license_name": "Pexels License",
                        "license_url": "https://www.pexels.com/license/",
                    }
            except PipelineError as exc:
                if config.studio_mode:
                    raise
                print(f"  asset warning: {shot.id} Pexels photo unavailable ({exc}); using procedural fallback")
                continue
        elif shot.source in {VisualSource.generated_image, VisualSource.generated_video}:
            workflow = Path(
                config.assets.comfyui_video_workflow
                if shot.source == VisualSource.generated_video
                else config.assets.comfyui_image_workflow
            )
            if comfy_available:
                selected = comfy.generate(
                    workflow, shot, root, config.video.width, config.video.height, config.video.fps
                )
                metadata = {
                    "external_id": shot.id,
                    "source_url": config.assets.comfyui_url,
                    "creator": "local ComfyUI workflow",
                    "license_name": "User-selected model/workflow license; verify before publishing",
                    "license_url": "",
                }
            elif config.studio_mode:
                raise QualityGateError(f"{shot.id} requires local generation but ComfyUI is unavailable")
        if not selected or not selected.exists():
            # Studio insists on a real asset for critical shots; preview renders the
            # procedural fallback instead so an unavailable stock clip cannot discard
            # a run that already has its script, voice and research.
            if config.studio_mode:
                raise QualityGateError(f"No acceptable asset was acquired for {shot.id}")
            if shot.critical:
                print(f"  asset warning: critical shot {shot.id} has no stock asset; using procedural fallback")
            continue
        width, height, duration, fps, tech = _technical_record(selected)
        focal_x, focal_y = _asset_focal_point(selected, duration)
        record = AssetRecord(
            id=f"asset-{shot.id}",
            source=shot.source,
            local_path=str(selected),
            source_url=metadata.get("source_url", ""),
            creator=metadata.get("creator", ""),
            license_name=metadata.get("license_name", ""),
            license_url=metadata.get("license_url", ""),
            width=width,
            height=height,
            duration=duration,
            fps=fps,
            semantic_score=0.75,
            technical_score=tech,
            focal_x=focal_x, focal_y=focal_y,
            selected_for=[shot.id],
            sha256=sha256(selected),
        )
        if config.studio_mode:
            required_scale=max(config.video.width/max(1,width),config.video.height/max(1,height))
            is_photo=selected.suffix.lower() in {".jpg",".jpeg",".png",".webp"}
            if required_scale > config.video.max_upscale:
                raise QualityGateError(
                    f"Asset for {shot.id} would be enlarged {required_scale:.2f}x; "
                    f"studio maximum is {config.video.max_upscale:.2f}x"
                )
            if not is_photo and fps and fps < 23.5:
                raise QualityGateError(f"Video asset for {shot.id} is only {fps:.2f} fps")
            if not is_photo and duration < (shot.end-shot.start)*shot.speed*.92:
                raise QualityGateError(
                    f"Video asset for {shot.id} is too short and would visibly loop "
                    f"({duration:.2f}s for a {(shot.end-shot.start)*shot.speed:.2f}s source need)"
                )
            if tech < config.quality.minimum_asset_technical_score:
                raise QualityGateError(
                    f"Asset for {shot.id} failed technical quality: {tech:.2f} < "
                    f"{config.quality.minimum_asset_technical_score:.2f}"
                )
        shot.asset_id = record.id
        records.append(record)
        by_shot[shot.id] = record
    atomic_json(output_dir / "asset_manifest.json", [r.model_dump(mode="json") for r in records])
    return AssetBundle(records=records, by_shot=by_shot)
