use std::fmt::Write;
struct Body {
    x: f64,
    y: f64,
    vx: f64,
    vy: f64,
}
fn bodies() -> String {
    let mut ps = Vec::with_capacity(1024);
    for i in 0..1024 {
        ps.push(Body {
            x: (i % 32) as f64,
            y: (i / 32) as f64,
            vx: 0.,
            vy: 0.,
        });
    }
    for _ in 0..64 {
        for i in 0..1024 {
            let (x, y) = (ps[i].x, ps[i].y);
            let (mut ax, mut ay) = (0., 0.);
            for q in &ps {
                let dx = q.x - x;
                let dy = q.y - y;
                let r = dx * dx + dy * dy + 0.01;
                let f = 1.0 / (r * r.sqrt());
                ax += dx * f;
                ay += dy * f;
            }
            ps[i].vx += ax * 0.01;
            ps[i].vy += ay * 0.01;
        }
        for p in &mut ps {
            p.x += p.vx * 0.01;
            p.y += p.vy * 0.01;
        }
    }
    let mut out = String::new();
    for p in ps {
        writeln!(
            out,
            "{} {} {} {}",
            p.x.to_bits(),
            p.y.to_bits(),
            p.vx.to_bits(),
            p.vy.to_bits()
        )
        .unwrap();
    }
    out
}
fn mandel() -> String {
    let mut out = String::new();
    for row in 0u64..800 {
        let cy = row as f64 / 400.0 - 1.0;
        let mut sum = 0u64;
        for col in 0u64..1200 {
            let cx = col as f64 / 400.0 - 2.0;
            let (mut x, mut y) = (0.0, 0.0);
            for _ in 0..384 {
                if x * x + y * y > 4.0 {
                    break;
                }
                let nx = x * x - y * y + cx;
                y = 2.0 * x * y + cy;
                x = nx;
                sum += col + 1;
            }
        }
        writeln!(out, "{sum}").unwrap();
    }
    out
}
// Generated canonical NDJSON only.
fn filter() -> String {
    let data = std::fs::read("data.ndjson").unwrap();
    let (mut n, mut id, mut total, mut count) = (0u64, 0u64, 0u64, 0u64);
    for &b in &data {
        if b >= 48 && b <= 57 {
            n = n * 10 + (b - 48) as u64;
        } else if b == 44 {
            id = n;
            n = 0;
        } else if b == 10 {
            if n >= 900000 {
                total += id + n;
                count += 1;
            }
            n = 0;
        }
    }
    format!("{count} {total}\n")
}
fn main() {
    let out = match std::env::args().nth(1).unwrap().as_str() {
        "mandel" => mandel(),
        "bodies" => bodies(),
        "json" => filter(),
        _ => panic!(),
    };
    print!("{out}");
}
