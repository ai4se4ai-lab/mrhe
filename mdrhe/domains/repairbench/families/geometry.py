"""geometry: vectors, shapes, transforms and bounding-box collisions."""

NAME = "geometry"

FILES = {
"geometry/__init__.py": '''"""2-D geometry helpers."""
from .api import area_of, perimeter_of, overlaps, rotate_point, centroid_of, distance
''',

"geometry/vector.py": '''"""2-D vectors as tuples."""
import math


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def scale(a, k):
    return (a[0] * k, a[1] * k)


def length(a):
    return math.hypot(a[0], a[1])


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]
''',

"geometry/shapes.py": '''"""Shape measures."""
import math

from .vector import length, sub


def polygon_area(points):
    """Shoelace formula; always non-negative."""
    s = 0.0
    n = len(points)
    for i in range(n):
        x1, y1 = points[i]
        x2, y2 = points[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2


def polygon_perimeter(points):
    n = len(points)
    return sum(length(sub(points[(i + 1) % n], points[i])) for i in range(n))


def circle_area(r):
    if r < 0:
        raise ValueError("negative radius")
    return math.pi * r * r


def centroid(points):
    n = len(points)
    return (sum(p[0] for p in points) / n, sum(p[1] for p in points) / n)
''',

"geometry/transform.py": '''"""Affine transforms."""
import math


def rotate(p, degrees, origin=(0.0, 0.0)):
    """Rotate p counter-clockwise around origin."""
    t = math.radians(degrees)
    x, y = p[0] - origin[0], p[1] - origin[1]
    return (origin[0] + x * math.cos(t) - y * math.sin(t),
            origin[1] + x * math.sin(t) + y * math.cos(t))


def translate(p, dx, dy):
    return (p[0] + dx, p[1] + dy)
''',

"geometry/bbox.py": '''"""Axis-aligned bounding boxes (xmin, ymin, xmax, ymax)."""


def bbox(points):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    return (min(xs), min(ys), max(xs), max(ys))


def intersects(a, b):
    """Boxes that share an edge or a corner intersect."""
    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]


def contains(box, p):
    return box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]
''',

"geometry/api.py": '''"""Public API."""
from .bbox import bbox, contains, intersects
from .shapes import centroid, circle_area, polygon_area, polygon_perimeter
from .transform import rotate
from .vector import length, sub


def area_of(shape):
    kind = shape["kind"]
    if kind == "circle":
        return circle_area(shape["r"])
    if kind == "rect":
        return shape["w"] * shape["h"]
    return polygon_area(shape["points"])


def perimeter_of(points):
    return polygon_perimeter(points)


def overlaps(points_a, points_b):
    return intersects(bbox(points_a), bbox(points_b))


def rotate_point(p, degrees, origin=(0.0, 0.0)):
    x, y = rotate(p, degrees, origin)
    return (round(x, 9), round(y, 9))


def centroid_of(points):
    return centroid(points)


def distance(a, b):
    return length(sub(a, b))


def inside(points, p):
    return contains(bbox(points), p)
''',
}

TESTS = [
    ("test_area_square", "from geometry.api import area_of\nassert area_of({'kind': 'polygon', 'points': [(0, 0), (2, 0), (2, 2), (0, 2)]}) == 4"),
    ("test_area_clockwise", "from geometry.api import area_of\nassert area_of({'kind': 'polygon', 'points': [(0, 0), (0, 2), (2, 2), (2, 0)]}) == 4"),
    ("test_area_triangle", "from geometry.api import area_of\nassert area_of({'kind': 'polygon', 'points': [(1, 1), (5, 1), (1, 4)]}) == 6"),
    ("test_area_rect", "from geometry.api import area_of\nassert area_of({'kind': 'rect', 'w': 3, 'h': 5}) == 15"),
    ("test_area_circle", "import math\nfrom geometry.api import area_of\nassert abs(area_of({'kind': 'circle', 'r': 2}) - 4 * math.pi) < 1e-9"),
    ("test_circle_negative", "from geometry.api import area_of\ntry:\n    area_of({'kind': 'circle', 'r': -1})\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('negative radius accepted')"),
    ("test_perimeter", "from geometry.api import perimeter_of\nassert perimeter_of([(0, 0), (3, 0), (3, 4)]) == 12"),
    ("test_perimeter_square", "from geometry.api import perimeter_of\nassert perimeter_of([(0, 0), (1, 0), (1, 1), (0, 1)]) == 4"),
    ("test_overlap", "from geometry.api import overlaps\nassert overlaps([(0, 0), (2, 2)], [(1, 1), (3, 3)])"),
    ("test_overlap_touch", "from geometry.api import overlaps\nassert overlaps([(0, 0), (1, 1)], [(1, 0), (2, 1)])"),
    ("test_no_overlap", "from geometry.api import overlaps\nassert not overlaps([(0, 0), (1, 1)], [(2, 2), (3, 3)])"),
    ("test_no_overlap_y", "from geometry.api import overlaps\nassert not overlaps([(0, 0), (1, 1)], [(0, 5), (1, 6)])"),
    ("test_rotate", "from geometry.api import rotate_point\nassert rotate_point((1, 0), 90) == (0.0, 1.0)"),
    ("test_rotate_origin", "from geometry.api import rotate_point\nassert rotate_point((2, 1), 180, origin=(1, 1)) == (0.0, 1.0)"),
    ("test_centroid", "from geometry.api import centroid_of\nassert centroid_of([(0, 0), (4, 0), (4, 2), (0, 2)]) == (2.0, 1.0)"),
    ("test_distance", "from geometry.api import distance\nassert distance((1, 1), (4, 5)) == 5"),
    ("test_inside", "from geometry.api import inside\nassert inside([(0, 0), (2, 2)], (2, 1)) and not inside([(0, 0), (2, 2)], (3, 1))"),
    ("test_cross", "from geometry.vector import cross\nassert cross((1, 0), (0, 1)) == 1"),
]

PUBLIC = ["test_area_rect", "test_distance", "test_cross", "test_area_square"]

FAULTS = [
    {"id": "shoelace-abs", "kind": "sign",
     "issue": "area_of({'kind': 'polygon', 'points': [(0, 0), (0, 2), (2, 2), (2, 0)]}) returns -4 for a clockwise square; areas must not be negative.",
     "edits": [("geometry/shapes.py", "    return abs(s) / 2", "    return s / 2")]},
    {"id": "shoelace-wrap", "kind": "off-by-one",
     "issue": "area_of for the triangle [(1, 1), (5, 1), (1, 4)] returns 7.5 instead of 6.",
     "edits": [("geometry/shapes.py", "        x2, y2 = points[(i + 1) % n]", "        x2, y2 = points[min(i + 1, n - 1)]")]},
    {"id": "perimeter-close", "kind": "off-by-one",
     "issue": "perimeter_of([(0, 0), (3, 0), (3, 4)]) returns 7 instead of 12; the closing edge back to the first point is missing.",
     "edits": [("geometry/shapes.py", "    return sum(length(sub(points[(i + 1) % n], points[i])) for i in range(n))",
                "    return sum(length(sub(points[i + 1], points[i])) for i in range(n - 1))")]},
    {"id": "touching", "kind": "boundary",
     "issue": "overlaps([(0, 0), (1, 1)], [(1, 0), (2, 1)]) returns False; boxes that share an edge should count as overlapping.",
     "edits": [("geometry/bbox.py", "    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]",
                "    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]")]},
    {"id": "overlap-y", "kind": "missing-condition",
     "issue": "overlaps([(0, 0), (1, 1)], [(0, 5), (1, 6)]) returns True even though the shapes are far apart vertically.",
     "edits": [("geometry/bbox.py", "    return a[0] <= b[2] and b[0] <= a[2] and a[1] <= b[3] and b[1] <= a[3]",
                "    return a[0] <= b[2] and b[0] <= a[2]")]},
    {"id": "rotate-sign", "kind": "sign",
     "issue": "rotate_point((1, 0), 90) returns (0.0, -1.0); rotation should be counter-clockwise.",
     "edits": [("geometry/transform.py", "            origin[1] + x * math.sin(t) + y * math.cos(t))", "            origin[1] - x * math.sin(t) + y * math.cos(t))")]},
    {"id": "rotate-origin", "kind": "missing-step",
     "issue": "rotate_point((2, 1), 180, origin=(1, 1)) returns (-2.0, -1.0); the rotation ignores the origin argument.",
     "edits": [("geometry/transform.py", "    x, y = p[0] - origin[0], p[1] - origin[1]\n    return (origin[0] + x * math.cos(t) - y * math.sin(t),\n            origin[1] + x * math.sin(t) + y * math.cos(t))",
                "    x, y = p[0], p[1]\n    return (x * math.cos(t) - y * math.sin(t),\n            x * math.sin(t) + y * math.cos(t))")]},
    {"id": "radius", "kind": "missing-validation",
     "issue": "area_of({'kind': 'circle', 'r': -1}) returns a positive area instead of raising ValueError for a negative radius.",
     "edits": [("geometry/shapes.py", '    if r < 0:\n        raise ValueError("negative radius")\n', "")]},
    {"id": "centroid", "kind": "wrong-index",
     "issue": "centroid_of([(0, 0), (4, 0), (4, 2), (0, 2)]) returns (2.0, 1.333) instead of (2.0, 1.0).",
     "edits": [("geometry/shapes.py", "    return (sum(p[0] for p in points) / n, sum(p[1] for p in points) / n)",
                "    return (sum(p[0] for p in points) / n, sum(p[1] for p in points) / (n - 1))")]},
    {"id": "inclusive", "kind": "boundary",
     "issue": "inside([(0, 0), (2, 2)], (2, 1)) returns False; a point on the boundary of the shape's box should count as inside.",
     "edits": [("geometry/bbox.py", "    return box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]", "    return box[0] < p[0] < box[2] and box[1] < p[1] < box[3]")]},
]
