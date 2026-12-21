from __future__ import annotations

import argparse
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image

from tools import dedupe


class DedupeDryRunTests(unittest.TestCase):
    def test_dry_run_does_not_write_metadata(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            dataset = Path(tmp_dir)
            brand_dir = dataset / "brand"
            brand_dir.mkdir()
            Image.new("RGB", (64, 64), "white").save(brand_dir / "logo.png")
            Image.new("RGB", (64, 64), "white").save(brand_dir / "001.png")
            (brand_dir / "metadata.json").write_text(
                json.dumps({"brand": "brand", "name": "Brand", "count": 2, "sources": []}),
                encoding="utf-8",
            )
            args = argparse.Namespace(dataset_dir=str(dataset), threshold=4, dry_run=True)

            with (
                patch.object(dedupe, "parse_args", return_value=args),
                patch.object(dedupe, "write_metadata") as write_metadata,
            ):
                dedupe.main()

            write_metadata.assert_not_called()


if __name__ == "__main__":
    unittest.main()
