"""Bypass / reject / absent-path tests for the merge guards."""
import pytest
from entityres.core import (ConfirmationRequired, MergeBlocked, Record,
                            cluster, compare)
from entityres.data import northharvest_records
from entityres.evals import evaluate

def test_eval_gate_passes():
    r = evaluate(); assert r["passed"]

def test_bypass_same_email_cannot_override_tax_conflict():
    a = Record("A", "Acme", email="x@a.example", phone="1", tax_id="T1")
    b = Record("B", "Acme", email="x@a.example", phone="1", tax_id="T2")
    assert compare(a, b).band == "blocked"

def test_bypass_transitive_merge_through_third_record_blocked():
    # Bridge record B matches A by email and C by name+city+phone, but
    # A and C hold conflicting tax ids: refused as a whole cluster.
    recs = [Record("A", "Acme Foods", "Holland", "ops@acme.example", "", "T1"),
            Record("B", "Acme Foods", "Holland", "ops@acme.example", "6165550100", ""),
            Record("C", "Acme Foods", "Holland", "", "6165550100", "T2")]
    with pytest.raises(MergeBlocked):
        cluster(recs)

def test_large_cluster_requires_confirmation():
    recs = [Record(f"R{i}", "Acme Foods", "Holland", "o@acme.example")
            for i in range(6)]
    with pytest.raises(ConfirmationRequired):
        cluster(recs)

def test_large_cluster_with_confirmation_proceeds():
    recs = [Record(f"R{i}", "Acme Foods", "Holland", "o@acme.example")
            for i in range(6)]
    assert len(cluster(recs, confirm_large=True)) == 1

def test_absent_identifiers_do_not_create_match():
    d = compare(Record("A", "Acme"), Record("B", "Beta"))
    assert d.band == "no-match"

def test_empty_name_never_matches_on_similarity():
    d = compare(Record("A", "", "Holland", phone="1"),
                Record("B", "", "Holland", phone="1"))
    assert d.band != "match"

def test_single_record_cluster_is_itself():
    assert cluster([Record("A", "Acme")]) == [["A"]]

def test_review_band_pairs_are_not_auto_merged():
    recs = [Record("A", "Harvest Lane Foods", "Grand Rapids"),
            Record("B", "Harvest Lane Logistics", "Grand Rapids")]
    assert cluster(recs) == [["A"], ["B"]]
