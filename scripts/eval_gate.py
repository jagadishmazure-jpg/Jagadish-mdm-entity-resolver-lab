"""Eval gate (weakest-link) for Jagadish-mdm-entity-resolver-lab.

Overall score is the MINIMUM dimension score, never an average:
one weak dimension fails the gate even if the rest are perfect.
Run: python3 scripts/eval_gate.py  (exit 0 = PASS, 1 = FAIL)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from entityres.evals import evaluate
if __name__ == "__main__":
    r = evaluate()
    for k, v in r["dimensions"].items():
        print(f"  {k:<22} {v:.3f}")
    print(f"  weakest-link overall  {r['overall']:.3f}  (threshold {r['threshold']:.2f})")
    print("GATE:", "PASS" if r["passed"] else "FAIL", "-", r["detail"])
    raise SystemExit(0 if r["passed"] else 1)
