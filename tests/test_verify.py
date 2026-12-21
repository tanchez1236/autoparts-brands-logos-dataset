from __future__ import annotations

import argparse
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from tools import verify


def _args(root: Path) -> argparse.Namespace:
    return argparse.Namespace(
        brands_file=str(root / "brands-list.txt"),
        dataset_dir=str(root / "dataset"),
        logos_dir=str(root / "logos"),
        data_file=str(root / "data" / "logos.json"),
        min_size=(64, 64),
    )


def _create_consistent_dataset(root: Path, with_logo: bool) -> None:
    brand_dir = root / "dataset" / "mann"
    brand_dir.mkdir(parents=True)
    (brand_dir / "metadata.json").write_text(
        json.dumps({"brand": "mann", "name": "MANN", "count": 1 if with_logo else 0, "sources": []}),
        encoding="utf-8",
    )
    (root / "brands-list.txt").write_text("MANN\n", encoding="utf-8")

    for variant in ("original", "optimized", "thumb"):
        variant_dir = root / "logos" / variant
        variant_dir.mkdir(parents=True)
        if with_logo:
            Image.new("RGBA", (64, 64), "white").save(variant_dir / "mann.png")

    data = []
    if with_logo:
        data.append({"name": "MANN", "slug": "mann", "image": {}})
    (root / "data").mkdir()
    (root / "data" / "logos.json").write_text(json.dumps(data), encoding="utf-8")


class VerifyTests(unittest.TestCase):
    def test_allows_brand_folder_without_logo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            _create_consistent_dataset(root, with_logo=False)

            with patch.object(verify, "parse_args", return_value=_args(root)):
                result = verify.main()

            self.assertEqual(result, 0)

    def test_rejects_stale_brand_list(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            _create_consistent_dataset(root, with_logo=False)
            (root / "brands-list.txt").write_text("Mann\n", encoding="utf-8")

            with patch.object(verify, "parse_args", return_value=_args(root)):
                result = verify.main()

            self.assertEqual(result, 1)


if __name__ == "__main__":
    unittest.main()
