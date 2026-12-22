"""Entity resolution: decide which records are the same real entity.

Layers, strongest first:
  1. Deterministic rules  - shared tax id or shared email => match;
     conflicting tax ids => hard block (never merge).
  2. Similarity score     - weighted name similarity (edit-distance
     ratio + token overlap), city and phone agreement. This stands
     in for semantic/embedding matching, honestly labelled as such.
  3. Bands                - >=0.85 match, 0.60-0.85 steward review,
     below that no-match. The review band is where precision is won.
  4. Clustering           - union-find over match pairs; merges above
     a size cap require explicit steward confirmation.
"""
from __future__ import annotations
import re
from dataclasses import dataclass

MATCH_AT, REVIEW_AT = 0.85, 0.60
MAX_AUTO_CLUSTER = 4

class MergeBlocked(Exception): pass
class ConfirmationRequired(Exception): pass

@dataclass(frozen=True)
class Record:
    rid: str
    name: str
    city: str = ""
    email: str = ""
    phone: str = ""
    tax_id: str = ""

def _norm(s): return re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()

def levenshtein(a: str, b: str) -> int:
    if a == b: return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j-1] + 1, prev[j-1] + (ca != cb)))
        prev = cur
    return prev[-1]

def name_similarity(a: str, b: str) -> float:
    ta, tb = _norm(a), _norm(b)
    if not ta or not tb: return 0.0
    # Soft token overlap: "foods" ~ "food" counts as a token match, so
    # singular/plural drift does not sink an otherwise identical name.
    unmatched = list(tb); matched = 0
    for t in ta:
        hit = next((u for u in unmatched
                    if 1 - levenshtein(t, u) / max(len(t), len(u)) >= 0.8), None)
        if hit is not None:
            matched += 1; unmatched.remove(hit)
    jaccard = matched / max(len(ta), len(tb))
    sa, sb = " ".join(ta), " ".join(tb)
    edit_ratio = 1 - levenshtein(sa, sb) / max(len(sa), len(sb))
    return round(0.6 * edit_ratio + 0.4 * jaccard, 4)

@dataclass
class Decision:
    a: str; b: str; score: float; band: str; reasons: tuple

def compare(x: Record, y: Record) -> Decision:
    reasons = []
    if x.tax_id and y.tax_id:
        if x.tax_id == y.tax_id:
            return Decision(x.rid, y.rid, 1.0, "match", ("same tax id",))
        return Decision(x.rid, y.rid, 0.0, "blocked", ("conflicting tax ids",))
    if x.email and x.email.lower() == y.email.lower():
        return Decision(x.rid, y.rid, 0.99, "match", ("same email",))
    score = 0.70 * name_similarity(x.name, y.name)
    reasons.append(f"name similarity {name_similarity(x.name, y.name):.2f}")
    if x.city and x.city.lower() == y.city.lower():
        score += 0.15; reasons.append("same city")
    if x.phone and x.phone == y.phone:
        score += 0.15; reasons.append("same phone")
    score = round(min(score, 1.0), 4)
    band = "match" if score >= MATCH_AT else "review" if score >= REVIEW_AT else "no-match"
    return Decision(x.rid, y.rid, score, band, tuple(reasons))

def cluster(records, confirm_large: bool = False) -> list:
    """Union-find over match-band pairs. Blocked pairs never merge,
    even transitively through a third record: the whole proposed
    cluster is checked for tax-id conflicts before it is returned."""
    parent = {r.rid: r.rid for r in records}
    def find(r):
        while parent[r] != r:
            parent[r] = parent[parent[r]]; r = parent[r]
        return r
    by_id = {r.rid: r for r in records}
    for i, x in enumerate(records):
        for y in records[i+1:]:
            d = compare(x, y)
            if d.band == "match":
                parent[find(x.rid)] = find(y.rid)
    groups = {}
    for r in records:
        groups.setdefault(find(r.rid), []).append(r.rid)
    out = []
    for members in groups.values():
        tax_ids = {by_id[m].tax_id for m in members if by_id[m].tax_id}
        if len(tax_ids) > 1:
            raise MergeBlocked(f"cluster {sorted(members)} holds conflicting tax ids")
        if len(members) > MAX_AUTO_CLUSTER and not confirm_large:
            raise ConfirmationRequired(
                f"cluster of {len(members)} exceeds auto-merge cap {MAX_AUTO_CLUSTER}")
        out.append(sorted(members))
    return sorted(out)

def precision_recall(labeled) -> dict:
    """labeled: [(Record, Record, is_same_entity)]. Match band = predicted
    positive; review band counts as NOT merged (precision-first)."""
    tp = fp = fn = tn = 0
    for x, y, same in labeled:
        predicted = compare(x, y).band == "match"
        if predicted and same: tp += 1
        elif predicted and not same: fp += 1
        elif not predicted and same: fn += 1
        else: tn += 1
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "precision": round(precision, 4), "recall": round(recall, 4)}
