import ast
import types
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "python.py"

tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
function = next(
    node for node in tree.body
    if isinstance(node, ast.FunctionDef) and node.name == "can_place"
)
namespace = {"GRID_W": 7, "GRID_H": 7, "grid": [[0] * 7 for _ in range(7)]}
exec(compile(ast.Module(body=[function], type_ignores=[]), str(SOURCE), "exec"), namespace)
piece = types.SimpleNamespace(shape=[(0, 0), (1, 0), (0, 1), (1, 1)])

for _ in range(100000):
    namespace["can_place"](piece, 3, 3)
