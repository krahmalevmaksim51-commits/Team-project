import ast
import types
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "python.py"


def load_functions(*names):
    tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
    nodes = [
        node
        for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.name in names
    ]
    module = ast.Module(body=nodes, type_ignores=[])
    namespace = {}
    exec(compile(module, str(SOURCE), "exec"), namespace)
    return namespace


class BlockBlastLogicTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.logic = load_functions("can_place", "any_moves", "check_lines", "clear_lines")

    def test_can_place_on_empty_cell(self):
        piece = types.SimpleNamespace(shape=[(0, 0)])
        namespace = self.logic
        namespace["grid"] = [[0] * 7 for _ in range(7)]
        namespace["GRID_W"] = namespace["GRID_H"] = 7
        self.assertTrue(namespace["can_place"](piece, 3, 3))

    def test_can_place_rejects_occupied_cell(self):
        namespace = self.logic
        namespace["grid"] = [[0] * 7 for _ in range(7)]
        namespace["grid"][3][3] = (255, 0, 0)
        namespace["GRID_W"] = namespace["GRID_H"] = 7
        piece = types.SimpleNamespace(shape=[(0, 0)])
        self.assertFalse(namespace["can_place"](piece, 3, 3))

    def test_can_place_rejects_right_border(self):
        namespace = self.logic
        namespace["grid"] = [[0] * 7 for _ in range(7)]
        namespace["GRID_W"] = namespace["GRID_H"] = 7
        piece = types.SimpleNamespace(shape=[(0, 0), (1, 0)])
        self.assertFalse(namespace["can_place"](piece, 6, 0))

    def test_can_place_rejects_negative_coordinate(self):
        namespace = self.logic
        namespace["grid"] = [[0] * 7 for _ in range(7)]
        namespace["GRID_W"] = namespace["GRID_H"] = 7
        piece = types.SimpleNamespace(shape=[(0, 0)])
        self.assertFalse(namespace["can_place"](piece, -1, 0))

    def test_can_place_rejects_top_bottom_and_right_boundaries(self):
        namespace = self.logic
        namespace["grid"] = [[0] * 7 for _ in range(7)]
        namespace["GRID_W"] = namespace["GRID_H"] = 7
        piece = types.SimpleNamespace(shape=[(0, 0)])
        for gx, gy in ((7, 0), (0, -1), (0, 7)):
            with self.subTest(gx=gx, gy=gy):
                self.assertFalse(namespace["can_place"](piece, gx, gy))

    def test_any_moves_returns_false_when_board_is_full(self):
        namespace = self.logic
        namespace["grid"] = [[(255, 0, 0)] * 7 for _ in range(7)]
        namespace["GRID_W"] = namespace["GRID_H"] = 7
        namespace["pieces"] = [types.SimpleNamespace(shape=[(0, 0)])]
        self.assertFalse(namespace["any_moves"]())

    def test_check_lines_detects_full_row(self):
        namespace = self.logic
        namespace["grid"] = [[(255, 0, 0)] * 7] + [[0] * 7 for _ in range(6)]
        namespace["GRID_W"] = namespace["GRID_H"] = 7
        namespace["animating_cells"] = []
        namespace["anim_timer"] = 0
        namespace["check_lines"]()
        self.assertEqual(namespace["animating_cells"], [([0], [])])
        self.assertEqual(namespace["anim_timer"], 20)

    def test_clear_lines_clears_row_and_scores(self):
        namespace = self.logic
        namespace["grid"] = [[(255, 0, 0)] * 7] + [[0] * 7 for _ in range(6)]
        namespace["clear_animations"] = []
        namespace["score"] = 0
        namespace["clear_lines"]([0], [])
        self.assertEqual(namespace["grid"][0], [0] * 7)
        self.assertEqual(namespace["score"], 50)
        self.assertEqual(len(namespace["clear_animations"]), 7)

    def test_check_lines_detects_full_column(self):
        namespace = self.logic
        namespace["grid"] = [[(255, 0, 0)] + [0] * 6 for _ in range(7)]
        namespace["GRID_W"] = namespace["GRID_H"] = 7
        namespace["animating_cells"] = []
        namespace["anim_timer"] = 0
        namespace["check_lines"]()
        self.assertEqual(namespace["animating_cells"], [([], [0])])

    def test_clear_crossing_row_and_column_only_clears_intersection_once(self):
        namespace = self.logic
        namespace["grid"] = [[0] * 7 for _ in range(7)]
        for i in range(7):
            namespace["grid"][0][i] = (255, 0, 0)
            namespace["grid"][i][0] = (255, 0, 0)
        namespace["clear_animations"] = []
        namespace["score"] = 0
        namespace["clear_lines"]([0], [0])
        self.assertEqual(namespace["score"], 100)
        self.assertEqual(len(namespace["clear_animations"]), 13)


if __name__ == "__main__":
    unittest.main()
