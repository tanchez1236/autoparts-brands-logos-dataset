from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
UTILS_DIR = ROOT_DIR / "scrapers" / "utils"
if str(UTILS_DIR) not in sys.path:
    sys.path.insert(0, str(UTILS_DIR))

from downloader import load_brands, slugify_brand_name
from validators import validate_image_file


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Verifica que cada marca tenga al menos una imagen valida.")
    parser.add_argument("--brands-file", default="brands-list.txt")
    parser.add_argument("--logos-dir", default="logos")
    parser.add_argument("--min-size", nargs=2, type=int, default=(64, 64), metavar=("WIDTH", "HEIGHT"))
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    original_dir = (ROOT_DIR / args.logos_dir / "original").resolve()
    brands = load_brands(ROOT_DIR / args.brands_file)

    if not original_dir.is_dir():
        print(f"Error: no se encontró el directorio de logos originales: {original_dir}", file=sys.stderr)
        return 1

    failures = 0
    for brand in brands:
        image_path = original_dir / f"{slugify_brand_name(brand)}.png"
        if not image_path.exists():
            print(f"[missing] {brand}: logo original inexistente")
            failures += 1
            continue

        is_valid, errors = validate_image_file(
            image_path,
            min_size=tuple(args.min_size),
            allowed_formats={"PNG"},
            skip_logo_heuristic=True,
        )
        if not is_valid:
            print(f"[invalid] {brand}: {image_path.name} -> {', '.join(errors)}")
            failures += 1

    if failures:
        print(f"Verificacion finalizada con {failures} marca(s) sin cobertura valida.")
        return 1

    print("Verificacion completada sin errores.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
