"""Demo for Jagadish-mdm-entity-resolver-lab. Run: python3 scripts/demo.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from entityres.data import demo
if __name__ == "__main__":
    print(demo())
