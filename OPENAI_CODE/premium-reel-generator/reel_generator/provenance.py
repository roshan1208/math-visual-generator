"""Asset and model provenance records for editorial/rights review."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

MANIFEST_FILENAME = "asset_manifest.json"


def manifest_path(run_dir: str | Path) -> Path:
    return Path(run_dir) / MANIFEST_FILENAME


def load_manifest(run_dir: str | Path) -> dict:
    path = manifest_path(run_dir)
    if path.exists():
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(payload, dict) and isinstance(payload.get("assets"), list):
                return payload
        except (OSError, json.JSONDecodeError):
            pass
    return {
        "schema_version": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "assets": [],
    }


def add_asset(run_dir: str | Path, record: dict[str, Any]) -> None:
    directory = Path(run_dir)
    directory.mkdir(parents=True, exist_ok=True)
    payload = load_manifest(directory)
    canonical = {
        "asset_id": record.get("asset_id") or _asset_id(record),
        "kind": record.get("kind"),
        "scene_index": record.get("scene_index"),
        "provider": record.get("provider"),
        "model": record.get("model"),
        "local_path": record.get("local_path"),
        "source_url": record.get("source_url"),
        "creator": record.get("creator"),
        "creator_url": record.get("creator_url"),
        "license_name": record.get("license_name"),
        "license_url": record.get("license_url"),
        "retrieved_at_utc": record.get("retrieved_at_utc")
        or datetime.now(timezone.utc).isoformat(),
        "sha256": record.get("sha256"),
        "query": record.get("query"),
        "prompt": record.get("prompt"),
        "metadata": record.get("metadata") or {},
    }
    assets = [item for item in payload["assets"] if item.get("asset_id") != canonical["asset_id"]]
    assets.append(canonical)
    payload["assets"] = sorted(
        assets,
        key=lambda item: (
            item.get("scene_index") is None,
            item.get("scene_index") if item.get("scene_index") is not None else 9999,
            str(item.get("kind")),
        ),
    )
    payload["generated_at_utc"] = datetime.now(timezone.utc).isoformat()
    manifest_path(directory).write_text(
        json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    write_credits(directory, payload)


def write_credits(run_dir: str | Path, manifest: dict | None = None) -> Path:
    directory = Path(run_dir)
    payload = manifest or load_manifest(directory)
    lines = ["# Asset credits", ""]
    external = [
        asset
        for asset in payload.get("assets", [])
        if asset.get("source_url") or asset.get("creator") or asset.get("license_name")
    ]
    if not external:
        lines.append("No external credited assets were used in this render.")
    else:
        for asset in external:
            scene = asset.get("scene_index")
            label = f"Scene {scene}" if scene is not None else str(asset.get("kind", "Asset")).title()
            provider = asset.get("provider") or "unknown provider"
            creator = asset.get("creator") or "unknown creator"
            source = asset.get("source_url") or "source URL not recorded"
            license_name = asset.get("license_name") or "license not recorded"
            license_url = asset.get("license_url")
            lines.append(f"- **{label}** — {provider}; creator: {creator}; source: {source}; license: {license_name}")
            if license_url:
                lines.append(f"  License terms: {license_url}")
    path = directory / "credits.md"
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return path


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_external_asset_rights(run_dir: str | Path) -> list[str]:
    problems: list[str] = []
    for asset in load_manifest(run_dir).get("assets", []):
        provider = str(asset.get("provider") or "")
        if provider in {"manim-template", "safe-hero-json", "procedural-sfx", "generated-placeholder"}:
            continue
        if not asset.get("license_name"):
            problems.append(f"{asset.get('asset_id')}: missing license_name")
        if provider == "pexels" and not asset.get("source_url"):
            problems.append(f"{asset.get('asset_id')}: missing Pexels source URL")
        if provider in {"local-music", "user-asset"} and not asset.get("sha256"):
            problems.append(f"{asset.get('asset_id')}: missing file hash")
    return problems


def _asset_id(record: dict[str, Any]) -> str:
    basis = json.dumps(
        {
            "kind": record.get("kind"),
            "scene_index": record.get("scene_index"),
            "provider": record.get("provider"),
            "local_path": record.get("local_path"),
            "source_url": record.get("source_url"),
            "sha256": record.get("sha256"),
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    return hashlib.sha256(basis.encode("utf-8")).hexdigest()[:20]
