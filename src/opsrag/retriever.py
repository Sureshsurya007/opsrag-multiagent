"""BM25 runbook retriever for grounded incident triage."""

import math
import re
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class RunbookDoc:
    doc_id: str
    title: str
    service: str
    content: str
    remediation_steps: list[str]


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_]+", text.lower())


class BM25Retriever:
    """In-memory BM25 retriever over SRE runbooks."""

    def __init__(self, docs: list[RunbookDoc], k1: float = 1.5, b: float = 0.75) -> None:
        self.docs = docs
        self.k1 = k1
        self.b = b
        self._tokens = [_tokenize(f"{d.title} {d.service} {d.content}") for d in docs]
        self._tf = [Counter(t) for t in self._tokens]
        self._avgdl = sum(len(t) for t in self._tokens) / max(len(docs), 1)
        df: Counter[str] = Counter()
        for toks in self._tokens:
            for term in set(toks):
                df[term] += 1
        n = len(docs)
        self._idf = {
            term: math.log(1 + (n - freq + 0.5) / (freq + 0.5))
            for term, freq in df.items()
        }

    def search(self, query: str, top_k: int = 2) -> list[tuple[RunbookDoc, float]]:
        q_terms = _tokenize(query)
        scored: list[tuple[RunbookDoc, float]] = []
        for idx, doc in enumerate(self.docs):
            dl = len(self._tokens[idx])
            score = 0.0
            for term in q_terms:
                if term not in self._tf[idx]:
                    continue
                tf = self._tf[idx][term]
                idf = self._idf.get(term, 0.0)
                denom = tf + self.k1 * (1 - self.b + self.b * (dl / max(self._avgdl, 1e-8)))
                score += idf * (tf * (self.k1 + 1)) / denom
            if score > 0:
                scored.append((doc, round(score, 4)))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]
