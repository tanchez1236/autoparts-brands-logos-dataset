from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from tools import generate_data


class GenerateDataTests(unittest.TestCase):
    def test_preserves_official_name(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            dataset = Path(tmp_dir) / "dataset"
            brand_dir = dataset / "mann"
            brand_dir.mkdir(parents=True)
            (brand_dir / "metadata.json").write_text(
                json.dumps({"brand": "mann", "name": "MANN", "count": 0, "sources": []}),
                encoding="utf-8",
            )

            entry = generate_data.build_entry("mann", dataset, "https://example.test")

            self.assertEqual(entry["name"], "MANN")


if __name__ == "__main__":
    unittest.main()
