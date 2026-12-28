#!/usr/bin/env python3
"""Build ENERGY025_Submission.zip with MANIFEST.txt and SHA256SUMS.txt, then verify the archive by re-extracting it.
Usage (from the folder that CONTAINS ENERGY025/ or from inside it):  python3 make_submission.py [ENERGY025_root] [out_dir]
Excludes only scratch: __pycache__, .DS_Store, *.tmp, preview folders (07_report/pv), editor backups (*~)."""
import hashlib, os, sys, zipfile, tempfile, datetime

root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__)))
out = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else root); os.makedirs(out, exist_ok=True)
EXCL_DIRS = {"__pycache__", "pv", ".git"}
def skip(p):
    b = os.path.basename(p)
    return b == ".DS_Store" or b.endswith((".tmp", "~")) or b in ("ENERGY025_Submission.zip", "MANIFEST.txt", "SHA256SUMS.txt")
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
files = []
for d, ds, fs in os.walk(root):
    ds[:] = sorted(x for x in ds if x not in EXCL_DIRS)
    for fn in sorted(fs):
        p = os.path.join(d, fn)
        if not skip(p): files.append(os.path.relpath(p, root))
stamp = datetime.datetime.now().isoformat(timespec="seconds")
man = [f"ENERGY-025 submission manifest — {stamp}", f"root: {root}", f"files: {len(files)}", "", "size_bytes  path"]
man += [f"{os.path.getsize(os.path.join(root, f)):>10d}  {f}" for f in files]
sums = [f"{sha(os.path.join(root, f))}  {f}" for f in files]
open(os.path.join(out, "MANIFEST.txt"), "w").write("\n".join(man) + "\n")
open(os.path.join(out, "SHA256SUMS.txt"), "w").write("\n".join(sums) + "\n")
zp = os.path.join(out, "ENERGY025_Submission.zip")
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files: z.write(os.path.join(root, f), "ENERGY025/" + f)
    z.write(os.path.join(out, "MANIFEST.txt"), "ENERGY025/MANIFEST.txt")
    z.write(os.path.join(out, "SHA256SUMS.txt"), "ENERGY025/SHA256SUMS.txt")
# ---- integrity test: CRC test, re-extract, compare every checksum
with zipfile.ZipFile(zp) as z:
    bad = z.testzip()
    with tempfile.TemporaryDirectory() as t:
        z.extractall(t)
        mism = [f for f in files if sha(os.path.join(t, "ENERGY025", f)) != sha(os.path.join(root, f))]
        n_ext = sum(len(fs) for _, _, fs in os.walk(t))
print(f"zip: {zp} ({os.path.getsize(zp)} bytes), {len(files)} files + 2 control files")
print(f"testzip: {'OK' if bad is None else 'CORRUPT: ' + bad}; re-extracted {n_ext} files; checksum mismatches: {len(mism)} {mism[:5]}")
print(f"zip sha256: {sha(zp)}")
sys.exit(0 if (bad is None and not mism) else 1)
