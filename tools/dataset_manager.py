from __future__ import annotations

import json
import os
import re
import tempfile
from pathlib import Path


def slugify_brand_name(brand: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", brand.lower()).strip("-")
    return slug or "unknown-brand"


def display_name_from_slug(slug: str) -> str:
    return re.sub(r"[-_]+", " ", slug).title()


def load_brands(brands_file: str | Path) -> list[str]:
    path = Path(brands_file)
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def ensure_brand_dir(dataset_root: str | Path, brand: str) -> Path:
    brand_dir = Path(dataset_root) / slugify_brand_name(brand)
    brand_dir.mkdir(parents=True, exist_ok=True)
    return brand_dir


def _metadata_path(brand_dir: Path) -> Path:
    return brand_dir / "metadata.json"


def read_metadata(brand_dir: Path, brand: str) -> dict:
    metadata_path = _metadata_path(brand_dir)
    if metadata_path.exists():
        return json.loads(metadata_path.read_text(encoding="utf-8"))
    return {"brand": brand, "count": 0, "sources": []}


def atomic_write_text(path: str | Path, text: str) -> None:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=destination.parent,
            prefix=f".{destination.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temporary = Path(handle.name)
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, destination)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()


def write_metadata(
    brand_dir: Path,
    brand: str,
    sources: set[str] | None = None,
    name: str | None = None,
) -> dict:
    existing = read_metadata(brand_dir, brand)
    chosen_sources = set(existing.get("sources", [])) if sources is None else set(sources)
    count = sum(1 for path in brand_dir.glob("*.png") if path.is_file())
    chosen_name = name if name is not None else existing.get("name") or brand
    metadata = {
        "brand": slugify_brand_name(brand),
        "name": chosen_name,
        "count": count,
        "sources": sorted(chosen_sources),
    }
    atomic_write_text(_metadata_path(brand_dir), json.dumps(metadata, indent=2, ensure_ascii=False) + "\n")
    return metadata


def update_brand_metadata(
    dataset_root: str | Path,
    brand: str,
    source: str | None = None,
    name: str | None = None,
) -> dict:
    brand_dir = ensure_brand_dir(dataset_root, brand)
    metadata = read_metadata(brand_dir, brand)
    sources = set(metadata.get("sources", []))
    if source:
        sources.add(source)
    return write_metadata(brand_dir, brand, sources=sources, name=name)


def brand_names_from_dataset(dataset_root: str | Path) -> dict[str, str]:
    root = Path(dataset_root)
    names: dict[str, str] = {}
    if not root.is_dir():
        return names

    for brand_dir in sorted((path for path in root.iterdir() if path.is_dir()), key=lambda path: path.name):
        metadata = read_metadata(brand_dir, brand_dir.name)
        name = metadata.get("name") or metadata.get("brand") or display_name_from_slug(brand_dir.name)
        names[brand_dir.name] = str(name)
    return names


def sync_brand_list(dataset_root: str | Path, brands_file: str | Path) -> dict[str, str]:
    names = brand_names_from_dataset(dataset_root)
    ordered_names = sorted(names.values(), key=str.casefold)
    atomic_write_text(brands_file, "\n".join(ordered_names) + "\n")
    return names
