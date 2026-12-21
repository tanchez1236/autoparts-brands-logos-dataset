from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from tools import manage_logos


class ManageLogosTests(unittest.TestCase):
    def test_add_brand_list_compares_by_slug(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            brand_list = Path(tmp_dir) / "brands-list.txt"
            brand_list.write_text("Bosch\n", encoding="utf-8")

            added = manage_logos.add_brand_to_list(brand_list, "bosch")

            self.assertFalse(added)
            self.assertEqual(brand_list.read_text(encoding="utf-8"), "Bosch\n")


if __name__ == "__main__":
    unittest.main()
