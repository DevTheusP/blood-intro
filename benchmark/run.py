"""Run after reference.py, from this directory. Linux only."""
import csv, itertools, os, platform, random, shutil, subprocess, tempfile, hashlib
from pathlib import Path
ROOT=Path.cwd()
W=ROOT/'work'
R=Path('results')
R.mkdir(exist_ok=True)
cases=['bodies','mandel','json']
for name in cases: assert (W/(name+'.ref')).stat().st_size>0
rng=random.Random(1729)
cpu=int(os.environ.get('CPU','8'))
os.sched_setaffinity(0,{cpu})
os.environ.update(BLOOD_CPU='native',BLOOD_OBJ_CACHE='0',BLOOD_JOBS='1',BLOOD_THREADS='1')
subprocess.run(['cc','-O2','measure.c','-o',W/'measure'],check=True)
cmd={
'Blood':'blood build --release --opt 3 --lto off',
'Rust':'rustc -C opt-level=3 -C target-cpu=native -C overflow-checks=no suite.rs',
'GCC':'g++ -std=c++20 -O3 -march=native -ffp-contract=off suite.cpp',
'Clang':'clang++ -std=c++20 -O3 -march=native -ffp-contract=off suite.cpp'}
cmd['BloodCheck']=cmd['Blood']
cmd['RustCheck']=cmd['Rust'].replace('checks=no','checks=yes')
with open(R/'machine.txt','w') as f:
    print(platform.system(),platform.release(),platform.machine(), 'CPU',cpu,file=f)
    print(next(x for x in open('/proc/cpuinfo') if 'model name' in x),file=f)
    for tool in ['blood','rustc','g++','clang++','python3']:
        print(subprocess.check_output([tool,'--version'],text=True).splitlines()[0],file=f)
    for key,v in cmd.items():print(key,v,file=f)
    for path in [W/'data.ndjson',*sorted(W.glob('*.ref')),Path('suite.cpp'),Path('suite.rs'),Path('blood/main.blood')]:
        print(path.name,path.stat().st_size,hashlib.file_digest(path.open('rb'),'sha256').hexdigest(),file=f)
csvfile=open(R/'raw.csv','w',buffering=1)
writer=csv.writer(csvfile,lineterminator='\n')
writer.writerow(['phase','case','round','order','target','ms','rss_kib','involuntary','major_faults'])
def measure(phase,case,r,pos,key,args,cwd):
    p=subprocess.run([W/'measure',*args],cwd=cwd,capture_output=True)
    if p.returncode: raise RuntimeError((key,p.stderr,p.stdout[:500]))
    if case!='build' and p.stdout!=(W/(case+'.ref')).read_bytes():
        raise ValueError((key,case,r,'incorrect output'))
    stats=p.stderr.decode().split('STATS ')[-1].split()
    assert len(stats)==4
    writer.writerow([phase,case,r,pos,key,*stats])
def build(key,r,pos,phase):
    with tempfile.TemporaryDirectory(dir=W) as tmp:
        d=Path(tmp)
        args=cmd[key].split()
        if key.startswith('Blood'):
            shutil.copy('blood/package.blood',d)
            src=Path('blood/main.blood').read_text()
            if key=='Blood':
                for fn in cases[:2]+['filter']:
                    src=src.replace('fn '+fn+'(', '@overflow(wrap)\nfn '+fn+'(')
            (d/'main.blood').write_text(src)
            args+=['--db',str(d/'db')]
        else:
            shutil.copy(args[-1],d)
        measure(phase,'build',r,pos,key,args+['-o','app'],d)
        shutil.copy(d/'app',W/key)
def orders(keys,cycles):
    # Even Williams design: balanced position and first-order carryover.
    n=len(keys)
    pattern=[0]+[i//2+1 if i%2==0 else n-1-i//2 for i in range(n-1)]
    for _ in range(cycles):
        rng.shuffle(keys)
        for shift in rng.sample(range(n),n):
            yield [keys[(i+shift)%n] for i in pattern]
for pos,key in enumerate(cmd):build(key,0,pos,'warmup')
for r,order in enumerate(orders(list(cmd)[:4],1),1):
    print('build',r,flush=True)
    for pos,key in enumerate(order):build(key,r,pos,'sample')
for r in range(2):
    for case in cases:
        for pos,key in enumerate(cmd):
            measure('warmup',case,r,pos,key,['./'+key,case],W)
schedule={case:list(orders(list(cmd),3)) for case in cases}
for r in range(18):
    print('round',r+1,flush=True)
    for case in rng.sample(cases,len(cases)):
        for pos,key in enumerate(schedule[case][r]):
            measure('sample',case,r+1,pos,key,['./'+key,case],W)
csvfile.close()
