from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools.dataset_manager import (
    brand_names_from_dataset,
    sync_brand_list,
    write_metadata,
)


class DatasetManagerTests(unittest.TestCase):
    def test_syncs_brand_list_from_dataset_folders(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            root = Path(tmp_dir)
            dataset = root / "dataset"
            brands_file = root / "brands-list.txt"

            for slug, name in (("zeta", "Zeta"), ("mann", "MANN")):
                brand_dir = dataset / slug
                brand_dir.mkdir(parents=True)
                (brand_dir / "metadata.json").write_text(
                    json.dumps({"brand": slug, "name": name, "count": 0, "sources": []}),
                    encoding="utf-8",
                )

            names = sync_brand_list(dataset, brands_file)

            self.assertEqual(names, {"mann": "MANN", "zeta": "Zeta"})
            self.assertEqual(brands_file.read_text(encoding="utf-8"), "MANN\nZeta\n")

    def test_write_metadata_preserves_official_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            brand_dir = Path(tmp_dir) / "mann"
            brand_dir.mkdir()
            (brand_dir / "logo.png").write_bytes(b"png")

            metadata = write_metadata(brand_dir, "mann", sources={"manual"}, name="MANN")

            self.assertEqual(metadata["name"], "MANN")
            self.assertEqual(metadata["count"], 1)
            self.assertEqual(brand_names_from_dataset(brand_dir.parent)["mann"], "MANN")


if __name__ == "__main__":
    unittest.main()
