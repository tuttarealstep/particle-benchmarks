use std::time::Instant;
fn init(n: usize) -> Vec<f64> {
    let mut p = vec![0.0; n * 4];
    for i in 0..n {
        let k = i * 4;
        p[k] = ((i * 17) % 1024) as f64;
        p[k + 1] = ((i * 31) % 768) as f64;
        p[k + 2] = (i % 29) as f64 * 0.25 - 3.5;
        p[k + 3] = (i % 23) as f64 * 0.25 - 2.75;
    }
    p
}
fn step(p: &mut [f64]) {
    for a in p.chunks_exact_mut(4) {
        let (mut x, mut y, mut vx, mut vy) = (a[0], a[1], a[2], a[3]);
        vy += 0.125;
        x += vx;
        y += vy;
        if x < 0.0 {
            x = -x;
            vx = -vx;
        } else if x > 1024.0 {
            x = 2048.0 - x;
            vx = -vx;
        }
        if y < 0.0 {
            y = -y;
            vy = -vy;
        } else if y > 768.0 {
            y = 1536.0 - y;
            vy = -vy;
        }
        a[0] = x;
        a[1] = y;
        a[2] = vx;
        a[3] = vy;
    }
}
fn checksum(p: &[f64]) -> f64 {
    p.iter()
        .enumerate()
        .map(|(i, v)| v * (i % 4 + 1) as f64)
        .sum()
}
fn main() {
    for n in [1000, 10000, 50000, 250000, 1000000] {
        let steps = std::cmp::max(2, 2000000 / n);
        let mut warm = init(n);
        for _ in 0..steps {
            step(&mut warm);
        }
        std::hint::black_box(checksum(&warm));
        drop(warm);
        for r in 0..5 {
            let mut p = init(n);
            let t = Instant::now();
            for _ in 0..steps {
                step(&mut p);
            }
            let ns = t.elapsed().as_nanos();
            println!("{n},{steps},{r},{ns},{}", checksum(&p));
        }
    }
}
