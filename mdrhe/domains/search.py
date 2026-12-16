"""BM25 document search over a fixed corpus (the DocumentSearch tool)."""
from __future__ import annotations

import math
import re
from collections import Counter

STOP = set("a an the of in on at to for and or is was were be by with as its it this that which who "
           "what when where did does do from into than then their there these those has have had".split())


def tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOP]


class BM25:
    def __init__(self, docs: dict[str, str], k1: float = 1.2, b: float = 0.75):
        self.ids = list(docs)
        self.texts = docs
        self.toks = {i: tokenize(docs[i]) for i in self.ids}
        self.tf = {i: Counter(t) for i, t in self.toks.items()}
        self.avgdl = sum(len(t) for t in self.toks.values()) / max(1, len(self.ids))
        df = Counter()
        for t in self.toks.values():
            df.update(set(t))
        n = len(self.ids)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}
        self.k1, self.b = k1, b

    def search(self, query: str, k: int = 3) -> list[str]:
        q = tokenize(query)
        scores = []
        for i in self.ids:
            tf, dl = self.tf[i], len(self.toks[i])
            s = 0.0
            for w in q:
                if w in tf:
                    f = tf[w]
                    s += self.idf.get(w, 0) * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
            if s > 0:
                scores.append((s, i))
        scores.sort(key=lambda x: (-x[0], x[1]))
        return [i for _, i in scores[:k]]
