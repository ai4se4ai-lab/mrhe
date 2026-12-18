"""matrixlite: small dense matrices with determinant, inverse, solving and statistics."""

NAME = "matrixlite"

FILES = {
"matrixlite/__init__.py": '''"""Dense matrices as lists of rows."""
from .api import det, inverse, solve, matmul, transpose, trace, column_means, rank
''',

"matrixlite/shape.py": '''"""Shape checks."""


def dims(a):
    if not a or not a[0]:
        raise ValueError("empty matrix")
    width = len(a[0])
    if any(len(row) != width for row in a):
        raise ValueError("ragged matrix")
    return len(a), width


def require_square(a):
    n, m = dims(a)
    if n != m:
        raise ValueError(f"matrix is {n}x{m}, not square")
    return n
''',

"matrixlite/basic.py": '''"""Elementwise and structural operations."""
from .shape import dims


def transpose(a):
    n, m = dims(a)
    return [[a[i][j] for i in range(n)] for j in range(m)]


def matmul(a, b):
    n, k = dims(a)
    k2, m = dims(b)
    if k != k2:
        raise ValueError(f"cannot multiply {n}x{k} by {k2}x{m}")
    return [[sum(a[i][t] * b[t][j] for t in range(k)) for j in range(m)] for i in range(n)]


def identity(n):
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


def copy(a):
    return [list(row) for row in a]
''',

"matrixlite/elim.py": '''"""Gaussian elimination with partial pivoting."""
from .basic import copy

EPS = 1e-12


def eliminate(a, rhs=None):
    """Reduce a copy of a (and rhs columns) to upper triangular form.
    Returns (u, rhs, swaps, pivots), where pivots lists the pivot columns."""
    u = copy(a)
    r = copy(rhs) if rhs is not None else None
    n, m = len(u), len(u[0])
    swaps, pivots, row = 0, [], 0
    for col in range(m):
        if row >= n:
            break
        best = max(range(row, n), key=lambda i: abs(u[i][col]))
        if abs(u[best][col]) < EPS:
            continue
        if best != row:
            u[row], u[best] = u[best], u[row]
            if r is not None:
                r[row], r[best] = r[best], r[row]
            swaps += 1
        for i in range(row + 1, n):
            f = u[i][col] / u[row][col]
            for j in range(col, m):
                u[i][j] -= f * u[row][j]
            if r is not None:
                for j in range(len(r[0])):
                    r[i][j] -= f * r[row][j]
        pivots.append(col)
        row += 1
    return u, r, swaps, pivots


def back_substitute(u, r):
    n = len(u)
    x = [[0.0] * len(r[0]) for _ in range(n)]
    for i in range(n - 1, -1, -1):
        for j in range(len(r[0])):
            s = r[i][j] - sum(u[i][k] * x[k][j] for k in range(i + 1, n))
            x[i][j] = s / u[i][i]
    return x
''',

"matrixlite/stats.py": '''"""Column statistics."""
from .shape import dims


def column_means(a):
    n, m = dims(a)
    return [sum(a[i][j] for i in range(n)) / n for j in range(m)]


def trace(a):
    n, m = dims(a)
    return sum(a[i][i] for i in range(min(n, m)))
''',

"matrixlite/api.py": '''"""Public API."""
from .basic import identity, matmul, transpose
from .elim import EPS, back_substitute, eliminate
from .shape import require_square
from .stats import column_means, trace


def det(a):
    n = require_square(a)
    u, _, swaps, pivots = eliminate(a)
    if len(pivots) < n:
        return 0.0
    d = -1.0 if swaps % 2 else 1.0
    for i in range(n):
        d *= u[i][i]
    return d


def rank(a):
    return len(eliminate(a)[3])


def solve(a, b):
    """Solve a x = b for a vector b."""
    n = require_square(a)
    u, r, _, pivots = eliminate(a, [[v] for v in b])
    if len(pivots) < n:
        raise ValueError("matrix is singular")
    return [row[0] for row in back_substitute(u, r)]


def inverse(a):
    n = require_square(a)
    u, r, _, pivots = eliminate(a, identity(n))
    if len(pivots) < n:
        raise ValueError("matrix is singular")
    return back_substitute(u, r)
''',
}

_SRC = "from matrixlite.api import det, inverse, solve, matmul, transpose, trace, column_means, rank\n"


def _t(name, body):
    return (name, _SRC + body.strip("\n"))


TESTS = [
    _t("test_det2", "assert abs(det([[3, 8], [4, 6]]) - (-14)) < 1e-9"),
    _t("test_det_swap", "assert abs(det([[0, 1], [1, 0]]) - (-1)) < 1e-9"),
    _t("test_det3", "assert abs(det([[2, 0, 1], [1, 3, 2], [1, 1, 2]]) - 6) < 1e-9"),
    _t("test_det_singular", "assert det([[1, 2], [2, 4]]) == 0.0"),
    _t("test_det_nonsquare", r"""
try:
    det([[1, 2, 3], [4, 5, 6]])
except ValueError:
    pass
else:
    raise AssertionError('non-square accepted')
"""),
    _t("test_solve", r"""
x = solve([[2, 1], [1, 3]], [3, 5])
assert abs(x[0] - 0.8) < 1e-9 and abs(x[1] - 1.4) < 1e-9
"""),
    _t("test_solve_pivot", r"""
x = solve([[0, 2], [3, 1]], [4, 5])
assert abs(x[0] - 1) < 1e-9 and abs(x[1] - 2) < 1e-9
"""),
    _t("test_solve_singular", r"""
try:
    solve([[1, 2], [2, 4]], [1, 2])
except ValueError:
    pass
else:
    raise AssertionError('singular system solved')
"""),
    _t("test_inverse", r"""
inv = inverse([[4, 7], [2, 6]])
ref = [[0.6, -0.7], [-0.2, 0.4]]
assert all(abs(inv[i][j] - ref[i][j]) < 1e-9 for i in range(2) for j in range(2))
"""),
    _t("test_inverse_roundtrip", r"""
a = [[1, 2, 0], [0, 1, 4], [5, 6, 0]]
p = matmul(a, inverse(a))
assert all(abs(p[i][j] - (1 if i == j else 0)) < 1e-9 for i in range(3) for j in range(3))
"""),
    _t("test_matmul", "assert matmul([[1, 2], [3, 4]], [[5], [6]]) == [[17], [39]]"),
    _t("test_matmul_bad", r"""
try:
    matmul([[1, 2]], [[1, 2]])
except ValueError:
    pass
else:
    raise AssertionError('shape mismatch accepted')
"""),
    _t("test_transpose", "assert transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]"),
    _t("test_trace", "assert trace([[1, 2], [3, 4]]) == 5"),
    _t("test_means", "assert column_means([[1, 2], [3, 6], [5, 10]]) == [3, 6]"),
    _t("test_rank", "assert rank([[1, 2], [2, 4]]) == 1 and rank([[1, 0], [0, 1]]) == 2"),
    _t("test_rank_wide", "assert rank([[1, 2, 3], [2, 4, 7]]) == 2"),
    _t("test_det_two_swaps", "assert abs(det([[0, 1, 0], [0, 0, 1], [1, 0, 0]]) - 1) < 1e-9"),
    _t("test_det_keeps_input", "a = [[0, 1], [1, 0]]\ndet(a)\nassert a == [[0, 1], [1, 0]]"),
    _t("test_inverse_singular", r"""
try:
    inverse([[1, 2], [2, 4]])
except ValueError:
    pass
else:
    raise AssertionError('singular matrix inverted')
"""),
    _t("test_empty", r"""
try:
    det([])
except ValueError:
    pass
else:
    raise AssertionError('empty matrix accepted')
"""),
    _t("test_ragged", r"""
try:
    transpose([[1, 2], [3]])
except ValueError:
    pass
else:
    raise AssertionError('ragged accepted')
"""),
]

PUBLIC = ["test_det2", "test_matmul", "test_transpose", "test_trace"]

FAULTS = [
    {"id": "swap-sign", "kind": "missing-step",
     "issue": "det([[0, 1], [1, 0]]) returns 1.0 instead of -1.0; determinants of matrices that need a row exchange have the wrong sign.",
     "edits": [("matrixlite/elim.py", "            swaps += 1\n", "")]},
    {"id": "no-pivot", "kind": "missing-step",
     "issue": "solve([[0, 2], [3, 1]], [4, 5]) raises ZeroDivisionError; a zero in the top-left corner should be handled by exchanging rows.",
     "edits": [("matrixlite/elim.py", "        best = max(range(row, n), key=lambda i: abs(u[i][col]))", "        best = row")]},
    {"id": "rhs-swap", "kind": "missing-step",
     "issue": "inverse([[4, 7], [2, 6]]) is correct, but solve([[0, 2], [3, 1]], [4, 5]) returns a wrong solution instead of [1, 2].",
     "edits": [("matrixlite/elim.py", "            if r is not None:\n                r[row], r[best] = r[best], r[row]\n", "")]},
    {"id": "rhs-update", "kind": "wrong-variable",
     "issue": "solve([[2, 1], [1, 3]], [3, 5]) returns [-0.2, 1.67] instead of [0.8, 1.4].",
     "edits": [("matrixlite/elim.py", "                    r[i][j] -= f * r[row][j]", "                    r[i][j] -= f * r[i][j]")]},
    {"id": "backsub-range", "kind": "off-by-one",
     "issue": "solve() and inverse() give wrong results for 3x3 systems: matmul(a, inverse(a)) is not the identity for a = [[1, 2, 0], [0, 1, 4], [5, 6, 0]].",
     "edits": [("matrixlite/elim.py", "            s = r[i][j] - sum(u[i][k] * x[k][j] for k in range(i + 1, n))", "            s = r[i][j] - sum(u[i][k] * x[k][j] for k in range(i + 2, n))")]},
    {"id": "means-divisor", "kind": "wrong-variable",
     "issue": "column_means([[1, 2], [3, 6], [5, 10]]) returns [4.5, 9.0] instead of [3.0, 6.0].",
     "edits": [("matrixlite/stats.py", "    return [sum(a[i][j] for i in range(n)) / n for j in range(m)]", "    return [sum(a[i][j] for i in range(n)) / m for j in range(m)]")]},
    {"id": "rank-wide", "kind": "wrong-condition",
     "issue": "rank([[1, 2, 3], [2, 4, 7]]) returns 1 instead of 2.",
     "edits": [("matrixlite/elim.py", "        if abs(u[best][col]) < EPS:\n            continue\n", "        if abs(u[best][col]) < EPS:\n            break\n")]},
    {"id": "nonsquare", "kind": "missing-validation",
     "issue": "det([[1, 2, 3], [4, 5, 6]]) returns a number instead of raising ValueError for a non-square matrix.",
     "edits": [("matrixlite/shape.py", "    if n != m:\n        raise ValueError(f\"matrix is {n}x{m}, not square\")\n", "")]},
    {"id": "ragged", "kind": "missing-validation",
     "issue": "transpose([[1, 2], [3]]) raises IndexError instead of the documented ValueError for ragged input.",
     "edits": [("matrixlite/shape.py", "    if any(len(row) != width for row in a):\n        raise ValueError(\"ragged matrix\")\n", "")]},
    {"id": "singular-ml", "kind": "missing-validation",
     "issue": "Singular matrices are not detected: rank([[1, 2], [2, 4]]) returns 2 instead of 1, and solve([[1, 2], [2, 4]], [1, 2]) raises ZeroDivisionError instead of ValueError.",
     "edits": [("matrixlite/elim.py", "EPS = 1e-12", "EPS = 0.0"),
               ("matrixlite/api.py", '    u, r, _, pivots = eliminate(a, [[v] for v in b])\n    if len(pivots) < n:\n        raise ValueError("matrix is singular")\n', '    u, r, _, pivots = eliminate(a, [[v] for v in b])\n')]},
    {"id": "transpose-index", "kind": "wrong-variable",
     "issue": "transpose([[1, 2, 3], [4, 5, 6]]) raises IndexError instead of returning [[1, 4], [2, 5], [3, 6]].",
     "edits": [("matrixlite/basic.py", "    return [[a[i][j] for i in range(n)] for j in range(m)]", "    return [[a[j][i] for i in range(n)] for j in range(m)]")]},
    {"id": "matmul-shape", "kind": "missing-validation",
     "issue": "matmul([[1, 2]], [[1, 2]]) raises IndexError instead of a ValueError that explains the shape mismatch.",
     "edits": [("matrixlite/basic.py", '    if k != k2:\n        raise ValueError(f"cannot multiply {n}x{k} by {k2}x{m}")\n', "")]},
    {"id": "identity", "kind": "wrong-condition",
     "issue": "inverse([[4, 7], [2, 6]]) returns wrong values, and matmul(a, inverse(a)) is not the identity matrix.",
     "edits": [("matrixlite/basic.py", "    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]", "    return [[1.0 if i <= j else 0.0 for j in range(n)] for i in range(n)]")]},
    {"id": "trace-range", "kind": "off-by-one",
     "issue": "trace([[1, 2], [3, 4]]) returns 1 instead of 5.",
     "edits": [("matrixlite/stats.py", "    return sum(a[i][i] for i in range(min(n, m)))", "    return sum(a[i][i] for i in range(min(n, m) - 1))")]},
    {"id": "swap-parity", "kind": "wrong-condition",
     "issue": "det([[0, 1, 0], [0, 0, 1], [1, 0, 0]]) returns -1.0 instead of 1.0; the sign is wrong whenever two row exchanges are needed.",
     "edits": [("matrixlite/api.py", "    d = -1.0 if swaps % 2 else 1.0", "    d = -1.0 if swaps else 1.0")]},
    {"id": "input-mutation", "kind": "aliasing",
     "issue": "det(a) modifies the caller's matrix: after det([[0, 1], [1, 0]]) the rows of the argument are exchanged.",
     "edits": [("matrixlite/elim.py", "    u = copy(a)", "    u = a")]},
    {"id": "solve-shape", "kind": "wrong-type",
     "issue": "solve([[2, 1], [1, 3]], [3, 5]) returns [[0.8], [1.4]] instead of the flat list [0.8, 1.4].",
     "edits": [("matrixlite/api.py", "    return [row[0] for row in back_substitute(u, r)]", "    return back_substitute(u, r)")]},
    {"id": "inverse-singular", "kind": "missing-validation",
     "issue": "inverse([[1, 2], [2, 4]]) raises ZeroDivisionError instead of ValueError('matrix is singular').",
     "edits": [("matrixlite/api.py", '    if len(pivots) < n:\n        raise ValueError("matrix is singular")\n    return back_substitute(u, r)', "    return back_substitute(u, r)")]},
    {"id": "empty", "kind": "missing-validation",
     "issue": "det([]) raises IndexError instead of ValueError('empty matrix').",
     "edits": [("matrixlite/shape.py", '    if not a or not a[0]:\n        raise ValueError("empty matrix")\n', "")]},
    {"id": "sign-ml", "kind": "wrong-condition",
     "issue": "det([[2, 0, 1], [1, 3, 2], [1, 1, 2]]) returns -6 instead of 6, although det([[0, 1], [1, 0]]) is correct.",
     "edits": [("matrixlite/elim.py", "                r[row], r[best] = r[best], r[row]\n            swaps += 1\n", "                r[row], r[best] = r[best], r[row]\n                swaps += 1\n"),
               ("matrixlite/api.py", "    d = -1.0 if swaps % 2 else 1.0", "    d = 1.0 if swaps % 2 else -1.0")]},
]
