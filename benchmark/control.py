"""Exploratory follow-up after observing the GCC/Clang difference."""
import csv, os, random, subprocess, statistics
from pathlib import Path

os.sched_setaffinity(0, {int(os.getenv('CPU','8'))})
w = Path('work')
keys = ['GCC','GCCscalar']
subprocess.run(['g++','-std=c++20','-O3','-march=native','-ffp-contract=off',
                '-fno-tree-vectorize','suite.cpp','-o',w/'GCCscalar'],check=True)
with open("results/instructions.txt","w") as f:
    for name in keys+['Clang','Blood','Rust']:
        print(name,file=f)
        for line in subprocess.check_output(['objdump','-d',w/name],text=True).splitlines():
            if 'vsqrt' in line or 'vdivpd' in line:
                print(line,file=f)
rng=random.Random(128)
orders=[keys,keys[::-1]]*9
rng.shuffle(orders)
times={k:[] for k in keys}
with open('results/control.csv','w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow(['phase','round','order','target','ms','rss_kib','involuntary','major_faults'])
    for i,order in enumerate([keys,keys[::-1]]+orders):
        for j,key in enumerate(order):
            p=subprocess.run(['./measure','./'+key,'bodies'],cwd=w,capture_output=True,check=True)
            assert p.stdout==(w/'bodies.ref').read_bytes()
            stats=p.stderr.decode().split('STATS ')[-1].split()
            out.writerow(['warmup' if i<2 else 'sample',i-1,j,key,*stats])
            if i>=2:times[key].append(float(stats[0]))
for k,t in times.items(): print(k,statistics.median(t))
