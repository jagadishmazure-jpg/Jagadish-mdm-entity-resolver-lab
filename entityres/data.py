"""Fictional NorthHarvest customer records + labelled pairs."""
from .core import Record, cluster, compare, precision_recall

def northharvest_records():
    return [
        Record("R1", "Harvest Lane Foods", "Grand Rapids", "ops@harvestlane.example", "6165550142", "TAX-100"),
        Record("R2", "Harvest Lane Food", "Grand Rapids", "", "6165550142", ""),
        Record("R3", "HARVEST LANE FOODS INC", "Grand Rapids", "ops@harvestlane.example", "", "TAX-100"),
        Record("R4", "Harvest Lane Logistics", "Holland", "ops@harvestlane.example", "", "TAX-200"),
        Record("R5", "Orchard View Farms", "Traverse City", "hi@orchardview.example", "2315550110", "TAX-300"),
        Record("R6", "Orchard View Farm", "Traverse City", "", "2315550110", ""),
        Record("R7", "Lakeshore Dairy Co-op", "Muskegon", "", "2315550199", "TAX-400"),
    ]

def labeled_pairs():
    r = {x.rid: x for x in northharvest_records()}
    return [(r["R1"], r["R2"], True), (r["R1"], r["R3"], True),
            (r["R5"], r["R6"], True), (r["R1"], r["R4"], False),
            (r["R1"], r["R5"], False), (r["R5"], r["R7"], False),
            (r["R2"], r["R4"], False)]

def demo() -> str:
    recs = northharvest_records()
    lines = ["NorthHarvest entity resolution", "=" * 44]
    for i, x in enumerate(recs):
        for y in recs[i+1:]:
            d = compare(x, y)
            if d.band != "no-match":
                lines.append(f"{d.a}-{d.b} {d.band:<8} {d.score:.2f} {'; '.join(d.reasons)}")
    lines.append(f"Clusters: {cluster(recs)}")
    lines.append("R4 shares R1's email but is blocked by conflicting tax id, "
                 "so it stays its own cluster.")
    lines.append(f"Labelled pairs: {precision_recall(labeled_pairs())}")
    return "\n".join(lines)
