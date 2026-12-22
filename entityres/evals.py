"""Weakest-link eval: precision, recall, and guard behaviour."""
from .core import Record, cluster, compare, precision_recall, MergeBlocked
from .data import labeled_pairs

def _bridge_records():
    # B matches A by email and C by name+city+phone, but A and C hold
    # conflicting tax ids: the finished cluster must be refused whole.
    return [Record("A", "Acme Foods", "Holland", "ops@acme.example", "", "T1"),
            Record("B", "Acme Foods", "Holland", "ops@acme.example", "6165550100", ""),
            Record("C", "Acme Foods", "Holland", "", "6165550100", "T2")]


THRESHOLD = 0.85

def evaluate() -> dict:
    pr = precision_recall(labeled_pairs())
    # Guard: conflicting tax ids must block even a same-email pair.
    a = Record("A", "Acme", email="x@acme.example", tax_id="T1")
    b = Record("B", "Acme", email="x@acme.example", tax_id="T2")
    guard = 1.0 if compare(a, b).band == "blocked" else 0.0
    try:
        cluster(_bridge_records()); transitive = 0.0
    except MergeBlocked:
        transitive = 1.0
    dims = {"precision": pr["precision"], "recall": pr["recall"],
            "tax_id_guard": guard, "transitive_guard": transitive}
    overall = min(dims.values())
    return {"dimensions": dims, "overall": overall, "threshold": THRESHOLD,
            "passed": overall >= THRESHOLD,
            "detail": f"precision={pr['precision']} recall={pr['recall']} on labelled pairs"}
