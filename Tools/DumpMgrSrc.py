"""Dump generated traffic manager DSL and parenthesis balance. Does not save assets."""
from pathlib import Path

src = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\Tools\BuildMilestone6.py").read_text(encoding="utf-8")
# Execute only the lane-table and manager-generation portion by importing helpers is hard;
# instead parse the last written source if present, else reconstruct from the builder constants.
preview = Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\BP_TrafficManager_src.txt")
if not preview.exists():
    raise SystemExit("missing manager source dump")
text = preview.read_text(encoding="utf-8")
print("lines", text.count("\n") + 1)
bal = 0
for i, line in enumerate(text.splitlines(), 1):
    bal += line.count("(") - line.count(")")
    if 480 <= i <= 530 or bal < 0:
        print(f"{i:03d} bal={bal:02d} {line}")
print("final", bal)
