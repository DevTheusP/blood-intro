"""Generate deterministic input and independent reference results (Python 3)."""
import json, math, struct
from pathlib import Path

def generate(path):
    total = count = 0
    with (path/'data.ndjson').open('w') as f:
        for i in range(3_000_000):
            amount = (i * 48271 + 12345) % 1000000
            f.write('{"id":%d,"amount":%d}\n' % (i,amount))
            if amount >= 900000:
                total += i + amount
                count += 1
    (path/'json.ref').write_text(f'{count} {total}\n')

def mandel(path):
    with (path/'mandel.ref').open('w') as f:
        for row in range(800):
            cy = row/400 - 1
            result = 0
            for col in range(1200):
                cx = col/400 - 2
                x = y = 0.
                k = 0
                while k < 384 and x*x + y*y <= 4:
                    x, y = x*x - y*y + cx, 2*x*y + cy
                    k += 1
                result += k * (col+1)
            print(result, file=f)

def bodies(path):
    ps = [(float(i%32),float(i//32),0.,0.) for i in range(1024)]
    for _ in range(64):
        nxt = []
        for x,y,vx,vy in ps:
            ax = ay = 0.
            for a,b,_,_ in ps:
                dx,dy = a-x,b-y
                r = dx*dx+dy*dy+0.01
                scale = 1/(r*math.sqrt(r))
                ax += dx*scale
                ay += dy*scale
            vx += ax*0.01
            vy += ay*0.01
            nxt.append((x+vx*0.01,y+vy*0.01,vx,vy))
        ps = nxt
    with (path/'bodies.ref').open('w') as f:
        for p in ps:
            print(*struct.unpack('4Q',struct.pack('4d',*p)),file=f)

if __name__ == '__main__':
    path = Path('work')
    path.mkdir(exist_ok=True)
    generate(path)
    bodies(path)
    mandel(path)
