    # Jagadish-mdm-entity-resolver-lab

    **Entity Resolver** — By Aventure Cloud.

    Which records are the same real customer? Deterministic rules first (shared tax id / email match; conflicting tax ids hard-block), then a weighted similarity score over name, city and phone, sorted into match / steward-review / no-match bands, then union-find clustering with guards against transitive bad merges and oversized auto-merges.

    Fictional company throughout: **NorthHarvest** (invented food-distribution
    business). All data is synthetic and offline. Standard library only,
    no network, no keys, no vendor product is used or named.

    ## Run it

    ```bash
    python3 scripts/demo.py        # worked example, exits 0
    python3 scripts/eval_gate.py   # weakest-link eval gate, exit 0 = PASS
    python3 -m pytest -q           # test suite (or: uv run --with pytest python -m pytest -q)
    ```

    ## How it works

    1. `entityres/core.py` — `compare()`, `cluster()`, `precision_recall()`, edit-distance + token similarity.
2. Review band is deliberately not auto-merged: precision first, stewards decide borderline pairs.
3. A cluster holding two tax ids is refused whole, even if each pairwise step looked fine.
4. Clusters over 4 records need explicit confirmation (`confirm_large=True`).

    ## Eval gate — weakest link

    `scripts/eval_gate.py` scores several dimensions and takes the
    **minimum** as the overall score. An average would let one broken
    dimension hide behind four good ones; master-data quality does not
    work that way in production either, so the gate does not allow it here.

    ## Honest limits

    - Similarity is edit-distance/token overlap standing in for semantic/embedding matching — no model is run.
- All-pairs comparison is O(n^2); production needs blocking keys before scoring.

    - Nothing here is deployed, connected to a real source system, or
      measured on real data. Numbers prove this lab's own behaviour only.
    - Rules and thresholds are hand-set teaching values, not tuned
      production parameters. A real programme would calibrate them on
      labelled data with data stewards in the loop.
