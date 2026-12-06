
from pathlib import Path
import sys

EXTS = {".jpg", ".jpeg", ".png"}

root = Path(
    sys.argv[1] if len(sys.argv) > 1
    else "ai_models/datasets/raw"
)

rows = []

for d in sorted(p for p in root.rglob("*") if p.is_dir()):
    n = sum(
        1 for f in d.iterdir()
        if f.suffix.lower() in EXTS
    )

    if n:
        rows.append((str(d.relative_to(root)), n))

for path, n in rows:
    print(f"{n:6d}  {path}")

print(
    f"\n{len(rows)} image folders, "
    f"{sum(n for _, n in rows)} images"
)
