"""graphkit: directed graphs, shortest paths, topological order and components."""

NAME = "graphkit"

FILES = {
"graphkit/__init__.py": '''"""Graph algorithms on small directed graphs."""
from .api import shortest_path, path_cost, build_order, reachable_from, components
''',

"graphkit/graph.py": '''"""Adjacency-list digraph with non-negative weights."""


class Graph:
    def __init__(self, directed=True):
        self.directed = directed
        self.adj = {}

    def add_node(self, n):
        self.adj.setdefault(n, {})

    def add_edge(self, a, b, w=1):
        if w < 0:
            raise ValueError("negative weights are not supported")
        self.add_node(a)
        self.add_node(b)
        self.adj[a][b] = w
        if not self.directed:
            self.adj[b][a] = w

    def neighbors(self, n):
        return sorted(self.adj.get(n, {}))

    def weight(self, a, b):
        return self.adj[a][b]

    def nodes(self):
        return sorted(self.adj)


def from_edges(edges, directed=True):
    g = Graph(directed)
    for e in edges:
        g.add_edge(*e)
    return g
''',

"graphkit/paths.py": '''"""Shortest paths (Dijkstra) and reachability."""
import heapq


def dijkstra(g, source):
    dist = {source: 0}
    prev = {}
    heap = [(0, source)]
    done = set()
    while heap:
        d, u = heapq.heappop(heap)
        if u in done:
            continue
        done.add(u)
        for v in g.neighbors(u):
            nd = d + g.weight(u, v)
            if v not in dist or nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heapq.heappush(heap, (nd, v))
    return dist, prev


def reconstruct(prev, source, target):
    if target != source and target not in prev:
        return None
    path = [target]
    while path[-1] != source:
        path.append(prev[path[-1]])
    return list(reversed(path))


def reachable(g, source):
    seen, stack = set(), [source]
    while stack:
        u = stack.pop()
        if u in seen:
            continue
        seen.add(u)
        stack.extend(g.neighbors(u))
    return sorted(seen)
''',

"graphkit/topo.py": '''"""Topological ordering (Kahn) with cycle detection."""


def topological(g):
    indeg = {n: 0 for n in g.nodes()}
    for u in g.nodes():
        for v in g.neighbors(u):
            indeg[v] += 1
    ready = sorted(n for n, d in indeg.items() if d == 0)
    order = []
    while ready:
        u = ready.pop(0)
        order.append(u)
        for v in g.neighbors(u):
            indeg[v] -= 1
            if indeg[v] == 0:
                ready.append(v)
                ready.sort()
    if len(order) != len(indeg):
        raise ValueError("graph has a cycle")
    return order
''',

"graphkit/components.py": '''"""Weakly connected components."""


def weak_components(g):
    undirected = {n: set() for n in g.nodes()}
    for u in g.nodes():
        for v in g.neighbors(u):
            undirected[u].add(v)
            undirected[v].add(u)
    seen, comps = set(), []
    for n in g.nodes():
        if n in seen:
            continue
        comp, stack = [], [n]
        while stack:
            u = stack.pop()
            if u in seen:
                continue
            seen.add(u)
            comp.append(u)
            stack.extend(undirected[u])
        comps.append(sorted(comp))
    return comps
''',

"graphkit/api.py": '''"""Public API over edge lists [(a, b[, w])]."""
from .components import weak_components
from .graph import from_edges
from .paths import dijkstra, reachable, reconstruct
from .topo import topological


def shortest_path(edges, source, target, directed=True):
    g = from_edges(edges, directed)
    if source not in g.adj:
        return None
    _, prev = dijkstra(g, source)
    return reconstruct(prev, source, target)


def path_cost(edges, source, target, directed=True):
    g = from_edges(edges, directed)
    dist, _ = dijkstra(g, source)
    return dist.get(target)


def build_order(dependencies):
    """dependencies: [(prerequisite, task)]; returns a valid order or raises on cycles."""
    return topological(from_edges(dependencies))


def reachable_from(edges, source):
    return reachable(from_edges(edges), source)


def components(edges):
    return weak_components(from_edges(edges))
''',
}

E = "[('a', 'b', 4), ('a', 'c', 1), ('c', 'b', 2), ('b', 'd', 1), ('c', 'd', 5)]"

TESTS = [
    ("test_path", f"from graphkit.api import shortest_path\nassert shortest_path({E}, 'a', 'd') == ['a', 'c', 'b', 'd']"),
    ("test_cost", f"from graphkit.api import path_cost\nassert path_cost({E}, 'a', 'd') == 4"),
    ("test_cost_self", f"from graphkit.api import path_cost\nassert path_cost({E}, 'a', 'a') == 0"),
    ("test_path_self", f"from graphkit.api import shortest_path\nassert shortest_path({E}, 'a', 'a') == ['a']"),
    ("test_unreachable", f"from graphkit.api import shortest_path, path_cost\nassert shortest_path({E}, 'd', 'a') is None and path_cost({E}, 'd', 'a') is None"),
    ("test_undirected", "from graphkit.api import path_cost\nassert path_cost([('a', 'b', 2), ('b', 'c', 3)], 'c', 'a', directed=False) == 5"),
    ("test_negative", "from graphkit.graph import Graph\ntry:\n    Graph().add_edge('a', 'b', -1)\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('negative weight accepted')"),
    ("test_order", "from graphkit.api import build_order\nassert build_order([('lib', 'app'), ('core', 'lib'), ('core', 'cli'), ('cli', 'app')]) == ['core', 'cli', 'lib', 'app']"),
    ("test_order_cycle", "from graphkit.api import build_order\ntry:\n    build_order([('a', 'b'), ('b', 'c'), ('c', 'a')])\nexcept ValueError:\n    pass\nelse:\n    raise AssertionError('cycle not detected')"),
    ("test_order_independent", "from graphkit.api import build_order\nassert build_order([('b', 'c'), ('a', 'c')]) == ['a', 'b', 'c']"),
    ("test_reachable", f"from graphkit.api import reachable_from\nassert reachable_from({E}, 'c') == ['b', 'c', 'd']"),
    ("test_reachable_cycle", "from graphkit.api import reachable_from\nassert reachable_from([('a', 'b'), ('b', 'a'), ('b', 'c')], 'a') == ['a', 'b', 'c']"),
    ("test_components", "from graphkit.api import components\nassert components([('a', 'b'), ('c', 'b'), ('x', 'y')]) == [['a', 'b', 'c'], ['x', 'y']]"),
    ("test_components_single", "from graphkit.api import components\nassert components([('a', 'b')]) == [['a', 'b']]"),
    ("test_missing_source", "from graphkit.api import shortest_path\nassert shortest_path([('a', 'b')], 'z', 'b') is None"),
    ("test_unweighted_cost", "from graphkit.api import path_cost\nassert path_cost([('a', 'b'), ('b', 'c')], 'a', 'c') == 2"),
    ("test_order_chain", "from graphkit.api import build_order\nassert build_order([('core', 'lib'), ('lib', 'app')]) == ['core', 'lib', 'app']"),
]

PUBLIC = ["test_cost_self", "test_reachable", "test_components_single", "test_negative"]

FAULTS = [
    {"id": "relax", "kind": "wrong-condition",
     "issue": "shortest_path(edges, 'a', 'd') returns ['a', 'b', 'd'] (cost 5) although ['a', 'c', 'b', 'd'] costs only 4.",
     "edits": [("graphkit/paths.py", "            if v not in dist or nd < dist[v]:", "            if v not in dist:")]},
    {"id": "reconstruct", "kind": "wrong-order",
     "issue": "shortest_path returns the path backwards, e.g. ['d', 'b', 'c', 'a'] for a route from 'a' to 'd'.",
     "edits": [("graphkit/paths.py", "    return list(reversed(path))", "    return path")]},
    {"id": "self-path", "kind": "boundary",
     "issue": "shortest_path(edges, 'a', 'a') returns None; the path from a node to itself should be ['a'].",
     "edits": [("graphkit/paths.py", "    if target != source and target not in prev:", "    if target not in prev:")]},
    {"id": "undirected", "kind": "missing-step",
     "issue": "path_cost([('a', 'b', 2), ('b', 'c', 3)], 'c', 'a', directed=False) returns None; undirected graphs should allow travelling edges both ways.",
     "edits": [("graphkit/graph.py", "        if not self.directed:\n            self.adj[b][a] = w\n", "")]},
    {"id": "negative", "kind": "missing-validation",
     "issue": "Graph.add_edge('a', 'b', -1) is accepted, which silently breaks Dijkstra; negative weights must raise ValueError.",
     "edits": [("graphkit/graph.py", '        if w < 0:\n            raise ValueError("negative weights are not supported")\n', "")]},
    {"id": "cycle", "kind": "missing-validation",
     "issue": "build_order([('a', 'b'), ('b', 'c'), ('c', 'a')]) returns an empty order instead of raising ValueError for a dependency cycle.",
     "edits": [("graphkit/topo.py", '    if len(order) != len(indeg):\n        raise ValueError("graph has a cycle")\n', "")]},
    {"id": "topo-ties", "kind": "wrong-order",
     "issue": "build_order([('b', 'c'), ('a', 'c')]) returns ['b', 'a', 'c']; independent tasks should be ordered alphabetically for reproducible builds.",
     "edits": [("graphkit/topo.py", "    ready = sorted(n for n, d in indeg.items() if d == 0)", "    ready = [n for n, d in reversed(list(indeg.items())) if d == 0]")]},
    {"id": "visited", "kind": "missing-check",
     "issue": "reachable_from([('a', 'b'), ('b', 'a'), ('b', 'c')], 'a') never returns; graphs with cycles hang.",
     "edits": [("graphkit/paths.py", "        u = stack.pop()\n        if u in seen:\n            continue\n        seen.add(u)\n        stack.extend(g.neighbors(u))",
                "        u = stack.pop()\n        seen.add(u)\n        stack.extend(g.neighbors(u))")]},
    {"id": "weak-ml", "kind": "copy-paste",
     "issue": "components([('a', 'b'), ('c', 'b'), ('x', 'y')]) splits 'c' into its own component; edge direction should be ignored. path_cost with directed=False is also wrong for some graphs.",
     "edits": [("graphkit/components.py", "            undirected[v].add(u)\n", ""),
               ("graphkit/graph.py", "        if not self.directed:\n            self.adj[b][a] = w\n", "")]},
    {"id": "self-cost", "kind": "missing-step",
     "issue": "path_cost(edges, 'a', 'a') returns None; the cost from a node to itself should be 0.",
     "edits": [("graphkit/paths.py", "    dist = {source: 0}", "    dist = {}")]},
    {"id": "cost-sum", "kind": "wrong-expression",
     "issue": "path_cost(edges, 'a', 'd') returns 1 instead of 4; the cost of a route should add up all its edge weights.",
     "edits": [("graphkit/paths.py", "            nd = d + g.weight(u, v)", "            nd = g.weight(u, v)")]},
    {"id": "node-reset", "kind": "wrong-update",
     "issue": "shortest_path(edges, 'a', 'd') returns None for the example graph; nodes with several outgoing edges seem to keep only the last edge added.",
     "edits": [("graphkit/graph.py", "        self.adj.setdefault(n, {})", "        self.adj[n] = {}")]},
    {"id": "indegree", "kind": "wrong-update",
     "issue": "build_order([('lib', 'app'), ('core', 'lib'), ('core', 'cli'), ('cli', 'app')]) schedules 'app' before all of its prerequisites are built.",
     "edits": [("graphkit/topo.py", "            indeg[v] += 1", "            indeg[v] = 1")]},
    {"id": "decrement", "kind": "off-by-one",
     "issue": "build_order([('core', 'lib'), ('lib', 'app')]) raises 'graph has a cycle' although the dependencies are acyclic.",
     "edits": [("graphkit/topo.py", "            indeg[v] -= 1", "            indeg[v] -= 2")]},
    {"id": "reach-self", "kind": "boundary",
     "issue": "reachable_from(edges, 'c') returns ['b', 'd'] and omits 'c' itself; the start node is always reachable.",
     "edits": [("graphkit/paths.py", "    return sorted(seen)", "    return sorted(seen - {source})")]},
    {"id": "reverse-weight", "kind": "wrong-variable",
     "issue": "path_cost([('a', 'b', 2), ('b', 'c', 3)], 'c', 'a', directed=False) returns 2 instead of 5; travelling an edge backwards ignores its weight.",
     "edits": [("graphkit/graph.py", "            self.adj[b][a] = w", "            self.adj[b][a] = 1")]},
    {"id": "default-weight", "kind": "wrong-constant",
     "issue": "path_cost([('a', 'b'), ('b', 'c')], 'a', 'c') returns 0; edges given without a weight should count as 1.",
     "edits": [("graphkit/graph.py", "    def add_edge(self, a, b, w=1):", "    def add_edge(self, a, b, w=0):")]},
    {"id": "component-order", "kind": "wrong-order",
     "issue": "components([('a', 'b'), ('c', 'b'), ('x', 'y')]) lists [['x', 'y'], ['a', 'b', 'c']]; components should be ordered by their smallest node.",
     "edits": [("graphkit/components.py", "    for n in g.nodes():\n        if n in seen:", "    for n in reversed(g.nodes()):\n        if n in seen:")]},
    {"id": "unreachable-ml", "kind": "wrong-default",
     "issue": "For a target that cannot be reached, shortest_path returns [] and path_cost returns 0; both should return None.",
     "edits": [("graphkit/paths.py", "    if target != source and target not in prev:\n        return None", "    if target != source and target not in prev:\n        return []"),
               ("graphkit/api.py", "    return dist.get(target)", "    return dist.get(target, 0)")]},
]
