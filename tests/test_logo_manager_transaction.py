from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.logo_manager import app


class DatasetTransactionTests(unittest.TestCase):
    def test_restores_files_and_brand_folder_on_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            dataset = root / "dataset"
            logos = root / "logos"
            brands_file = root / "brands-list.txt"
            data_file = root / "data" / "logos.json"
            brand_dir = dataset / "brand"
            brand_dir.mkdir(parents=True)
            (brand_dir / "logo.png").write_bytes(b"original")
            brands_file.write_text("Brand\n", encoding="utf-8")
            data_file.parent.mkdir()
            data_file.write_text("[]\n", encoding="utf-8")
            for variant in app.VARIANTS:
                variant_dir = logos / variant
                variant_dir.mkdir(parents=True)
                (variant_dir / "brand.png").write_bytes(b"original")

            with (
                patch.object(app, "DATASET_DIR", dataset),
                patch.object(app, "LOGOS_DIR", logos),
                patch.object(app, "BRANDS_FILE", brands_file),
                patch.object(app, "DATA_FILE", data_file),
            ):
                with self.assertRaises(RuntimeError):
                    with app._dataset_transaction("brand"):
                        (brand_dir / "logo.png").write_bytes(b"changed")
                        brands_file.write_text("Changed\n", encoding="utf-8")
                        data_file.write_text("[{}]\n", encoding="utf-8")
                        (logos / "original" / "brand.png").write_bytes(b"changed")
                        raise RuntimeError("failed")

            self.assertEqual((brand_dir / "logo.png").read_bytes(), b"original")
            self.assertEqual(brands_file.read_text(encoding="utf-8"), "Brand\n")
            self.assertEqual(data_file.read_text(encoding="utf-8"), "[]\n")
            self.assertEqual((logos / "original" / "brand.png").read_bytes(), b"original")


if __name__ == "__main__":
    unittest.main()
