from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


class BlockBlastProjectTests(unittest.TestCase):
    def test_source_file_exists(self):
        self.assertTrue((ROOT / "src" / "python.py").is_file())

    def test_grid_size_is_7_by_7(self):
        source = (ROOT / "src" / "python.py").read_text(encoding="utf-8")
        self.assertIn("GRID_W, GRID_H = 7, 7", source)

    def test_required_functions_exist(self):
        source = (ROOT / "src" / "python.py").read_text(encoding="utf-8")
        for name in ("can_place", "place", "check_lines", "clear_lines", "reset_game"):
            self.assertIn(f"def {name}", source)

    def test_game_loop_exists(self):
        source = (ROOT / "src" / "python.py").read_text(encoding="utf-8")
        self.assertIn("while True:", source)

    def test_readme_exists(self):
        self.assertTrue((ROOT / "README.md").is_file())


if __name__ == "__main__":
    unittest.main()
