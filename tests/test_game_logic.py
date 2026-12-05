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
        cls.logic = load_functions("can_place", "check_lines", "clear_lines")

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


if __name__ == "__main__":
    unittest.main()
