from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
TOOLS_DIR = ROOT_DIR / "tools"
UTILS_DIR = ROOT_DIR / "scrapers" / "utils"
for path in (str(TOOLS_DIR), str(UTILS_DIR)):
    if path not in sys.path:
        sys.path.insert(0, path)

from dataset_manager import (
    brand_names_from_dataset,
    load_brands,
    read_metadata,
    slugify_brand_name,
)
from validators import validate_image_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Verifica la coherencia del dataset publicado.")
    parser.add_argument("--brands-file", default="brands-list.txt")
    parser.add_argument("--dataset-dir", default="dataset")
    parser.add_argument("--logos-dir", default="logos")
    parser.add_argument("--data-file", default="data/logos.json")
    parser.add_argument("--min-size", nargs=2, type=int, default=(64, 64), metavar=("WIDTH", "HEIGHT"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    dataset_dir = (ROOT_DIR / args.dataset_dir).resolve()
    original_dir = (ROOT_DIR / args.logos_dir / "original").resolve()
    brands_file = (ROOT_DIR / args.brands_file).resolve()
    data_file = (ROOT_DIR / args.data_file).resolve()

    if not dataset_dir.is_dir():
        print(f"Error: no se encontró el dataset: {dataset_dir}", file=sys.stderr)
        return 1

    failures = 0
    expected_names = brand_names_from_dataset(dataset_dir)
    listed_names = load_brands(brands_file)
    listed_slugs = [slugify_brand_name(name) for name in listed_names]
    if len(listed_slugs) != len(set(listed_slugs)):
        print("[invalid] brands-list.txt: contiene nombres duplicados")
        failures += 1

    expected_list = sorted(expected_names.values(), key=str.casefold)
    if listed_names != expected_list:
        print("[invalid] brands-list.txt: no coincide con las carpetas de dataset/")
        failures += 1

    if not original_dir.is_dir():
        print(f"Error: no se encontró el directorio de logos originales: {original_dir}", file=sys.stderr)
        return 1

    original_slugs = {path.stem for path in original_dir.glob("*.png")}
    try:
        entries = json.loads(data_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Error: no se pudo leer {data_file}: {exc}", file=sys.stderr)
        return 1

    data_slugs = [entry.get("slug") for entry in entries]
    if len(data_slugs) != len(set(data_slugs)):
        print("[invalid] data/logos.json: contiene slugs duplicados")
        failures += 1

    if original_slugs != set(data_slugs):
        print("[invalid] logos/original y data/logos.json tienen conjuntos distintos")
        failures += 1

    for variant in ("optimized", "thumb"):
        variant_slugs = {path.stem for path in (ROOT_DIR / args.logos_dir / variant).glob("*.png")}
        if variant_slugs != original_slugs:
            print(f"[invalid] logos/{variant}: no coincide con logos/original")
            failures += 1

    for slug in sorted(original_slugs):
        if slug not in expected_names:
            print(f"[invalid] {slug}: logo publicado sin carpeta en dataset/")
            failures += 1
            continue

        image_path = original_dir / f"{slug}.png"
        is_valid, errors = validate_image_file(
            image_path,
            min_size=tuple(args.min_size),
            allowed_formats={"PNG"},
            skip_logo_heuristic=True,
        )
        if not is_valid:
            print(f"[invalid] {slug}: {image_path.name} -> {', '.join(errors)}")
            failures += 1

    for slug in sorted(set(expected_names) - original_slugs):
        print(f"[missing-logo] {slug}: la marca existe sin logo publicado")

    for entry in entries:
        slug = entry.get("slug")
        if slug in expected_names and entry.get("name") != expected_names[slug]:
            print(f"[invalid] {slug}: nombre de data/logos.json no coincide con metadata")
            failures += 1

    for slug in sorted(expected_names):
        brand_dir = dataset_dir / slug
        metadata_path = brand_dir / "metadata.json"
        if not metadata_path.exists():
            print(f"[invalid] {slug}: falta metadata.json")
            failures += 1
            continue
        metadata = read_metadata(brand_dir, slug)
        png_count = sum(1 for path in brand_dir.glob("*.png") if path.is_file())
        if metadata.get("brand") != slug or metadata.get("count") != png_count:
            print(f"[invalid] {slug}: metadata inconsistente")
            failures += 1

    if failures:
        print(f"Verificacion finalizada con {failures} error(es).")
        return 1

    print("Verificacion completada sin errores.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
