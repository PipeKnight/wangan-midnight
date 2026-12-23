"""Report zero-filled sectors per file and in unallocated space, to spot stripped or dummied data."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "local/backend/scripts"))
from disc import Image

S = 2048
image = Image(sys.argv[1])
total = image.size // S
zero = bytearray(total)
blank = bytes(S)
with open(sys.argv[1], "rb") as f:
    at = 0
    while chunk := f.read(4 << 20):
        if not chunk.count(0) == len(chunk):
            for i in range(0, len(chunk), S):
                zero[at + i // S] = chunk[i:i + S] == blank
        else:
            zero[at:at + len(chunk) // S] = b"\1" * (len(chunk) // S)
        at += len(chunk) // S
used, rows = bytearray(total), []
for path, _, sector, size in image.files():
    n = (size + S - 1) // S
    used[sector:sector + n] = b"\1" * n
    rows.append({"file": path, "sector": sector, "bytes": size, "zero": round(sum(zero[sector:sector + n]) / n, 4) if n else None})
free = [i for i in range(total) if not used[i]]
json.dump({"sectors": total, "zero_sectors": sum(zero), "unallocated": len(free),
           "unallocated_nonzero": sum(not zero[i] for i in free),
           "mostly_zero_files": [r for r in rows if r["zero"] is None or r["zero"] > .5], "files": rows},
          open(sys.argv[2], "w"), indent=1)
