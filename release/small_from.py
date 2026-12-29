"""python small_from.py <full old zip> <full new zip> <small old zip> <new folder>: the small version of a new release = the old small one with the files that changed between the two full ones.
Stops when a changed file was different in the small version already (then it must be made small by hand)."""
import os, sys, zipfile
a, b, c = (zipfile.ZipFile(p) for p in sys.argv[1:4]); out = sys.argv[4]; assert not os.path.exists(out), out + " exists"
A, B, C = ({i.filename: (i.CRC, i.file_size) for i in z.infolist() if not i.is_dir()} for z in (a, b, c))
new = [n for n in B if n not in A]; gone = [n for n in A if n not in B]; changed = [n for n in B if n in A and A[n] != B[n]]
print(len(A), len(B), len(C), "new", len(new), "changed", len(changed), "gone", len(gone))
bad = [n for n in changed + gone if n in C and C[n] != A[n]]; print("changed:", *changed, sep="\n  "); print("BY HAND:", bad)
if bad and "force" not in sys.argv: sys.exit(1)
for n in C:
    if n not in gone and n not in changed: c.extract(n, out)
for n in new + changed: b.extract(n, out)
print("made", out, sum(B[n][1] for n in new) / 1e6, "MB new, unpacked")
