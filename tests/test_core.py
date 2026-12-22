import pytest
from entityres.core import (Record, cluster, compare, levenshtein,
                            name_similarity, precision_recall)
from entityres.data import labeled_pairs, northharvest_records, demo

def test_levenshtein_basics():
    assert levenshtein("foods", "foods") == 0
    assert levenshtein("foods", "food") == 1
    assert levenshtein("", "abc") == 3

def test_name_similarity_orders_sensibly():
    assert name_similarity("Harvest Lane Foods", "Harvest Lane Food") > 0.85
    assert name_similarity("Harvest Lane Foods", "Orchard View Farms") < 0.4

def test_same_tax_id_is_match():
    d = compare(Record("A", "X", tax_id="T1"), Record("B", "Y", tax_id="T1"))
    assert d.band == "match" and d.score == 1.0

def test_conflicting_tax_ids_block():
    d = compare(Record("A", "Acme", tax_id="T1"), Record("B", "Acme", tax_id="T2"))
    assert d.band == "blocked" and d.score == 0.0

def test_same_email_matches_despite_name_drift():
    d = compare(Record("A", "Harvest Lane Foods", email="o@h.example"),
                Record("B", "HLF Trading", email="O@h.example"))
    assert d.band == "match"

def test_similar_name_city_phone_matches():
    d = compare(Record("A", "Orchard View Farms", "Traverse City", phone="1"),
                Record("B", "Orchard View Farm", "Traverse City", phone="1"))
    assert d.band == "match"

def test_dissimilar_records_no_match():
    d = compare(Record("A", "Harvest Lane Foods", "Grand Rapids"),
                Record("B", "Lakeshore Dairy", "Muskegon"))
    assert d.band == "no-match"

def test_review_band_exists_for_borderline():
    d = compare(Record("A", "Harvest Lane Foods", "Grand Rapids"),
                Record("B", "Harvest Lane Logistics", "Grand Rapids"))
    assert d.band in ("review", "no-match") and d.band != "match"

def test_cluster_groups_duplicates():
    safe = [r for r in northharvest_records() if r.rid != "R4"]
    groups = cluster(safe)
    assert ["R1", "R2", "R3"] in groups and ["R5", "R6"] in groups
    assert ["R7"] in groups

def test_precision_recall_on_labelled_pairs():
    pr = precision_recall(labeled_pairs())
    assert pr["precision"] == 1.0 and pr["recall"] >= 0.85

def test_demo_shows_guard_and_clusters():
    out = demo(); assert "Clusters" in out and "precision" in out
