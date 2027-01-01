"""Verify complete blocks and report all samples without outlier removal."""
import csv, random, statistics as st
from pathlib import Path
from collections import Counter

R = Path("results")
rows = list(csv.DictReader((R/"raw.csv").open()))
targets = ["Blood", "Rust", "GCC", "Clang", "BloodCheck", "RustCheck"]
rng = random.Random(2031)
assert len(rows) == 6 + 16 + 3*6*20
data = {}
with (R/"summary.csv").open("w") as f, (R/"paired.csv").open("w") as g:
    summary = csv.writer(f, lineterminator="\n")
    paired = csv.writer(g, lineterminator="\n")
    summary.writerow("case target n median_ms p25_ms p75_ms min_ms max_ms median_peak_kib".split())
    paired.writerow("case numerator denominator median_ratio boot_p025 boot_p975".split())
    for case in ["bodies", "mandel", "json", "build"]:
        n = 4 if case == "build" else 18
        keys = targets[:4] if n == 4 else targets
        for key in keys:
            cells = [r for r in rows if r["phase"] == "sample" and r["case"] == case and r["target"] == key]
            assert [int(r["round"]) for r in cells] == list(range(1,n+1))
            assert Counter(int(r["order"]) for r in cells) == Counter(list(range(len(keys)))*(n//len(keys)))
            xs = [float(r["ms"]) for r in cells]
            data[key] = xs
            q = st.quantiles(xs, n=4, method="inclusive")
            stats = [st.median(xs), q[0], q[2], min(xs), max(xs)]
            summary.writerow([case,key,n,*[round(x,3) for x in stats],st.median(int(r["rss_kib"]) for r in cells)])
        if n == 4: continue
        for a,b in [("Blood","Rust"),("Blood","GCC"),("Blood","Clang"),("BloodCheck","RustCheck"),("BloodCheck","Blood"),("RustCheck","Rust"),("GCC","Clang")]:
            ratios = [x/y for x,y in zip(data[a],data[b])]
            dist=sorted(st.median(rng.choices(ratios,k=n)) for _ in range(10000))
            paired.writerow([case,a,b,*[round(x,5) for x in (st.median(ratios),dist[249],dist[9749])]])
