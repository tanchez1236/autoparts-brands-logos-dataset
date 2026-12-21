from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools import process_logos


class ProcessLogosTests(unittest.TestCase):
    def test_invalid_source_propagates_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            brand_dir = Path(tmp_dir) / "brand"
            logos_dir = Path(tmp_dir) / "logos"
            brand_dir.mkdir()
            (brand_dir / "logo.png").write_bytes(b"not an image")

            with self.assertRaises(RuntimeError):
                process_logos.process_brand(brand_dir, logos_dir, "brand", True)


if __name__ == "__main__":
    unittest.main()
