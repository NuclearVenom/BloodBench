#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut n: i64 = 96;
    let mut x = vec![0.0f64; (n) as usize];
    let mut y = vec![0.0f64; (n) as usize];
    let mut u = vec![0.0f64; (n) as usize];
    let mut v = vec![0.0f64; (n) as usize];
    for i in 0i64..n {
        x[(i) as usize] = (((((((i * 173) + seed) % 199) - 99)) as f64) / 100.0);
        y[(i) as usize] = (((((((i * i) + (seed * i)) % 211) - 105)) as f64) / 100.0);
        u[(i) as usize] = (0.1 * y[(i) as usize]);
        v[(i) as usize] = ((-0.1) * x[(i) as usize]);
    }
    for t in 0i64..72 {
        for i in 0i64..n {
            let mut ax: f64 = 0.0;
            let mut ay: f64 = 0.0;
            for j in 0i64..n {
                let mut dx: f64 = (x[(j) as usize] - x[(i) as usize]);
                let mut dy: f64 = (y[(j) as usize] - y[(i) as usize]);
                let mut r: f64 = (((dx * dx) + (dy * dy)) + 0.001);
                let mut fac: f64 = (1e-05 / (r * (r).sqrt()));
                ax = (ax + (fac * dx));
                ay = (ay + (fac * dy));
            }
            u[(i) as usize] = (u[(i) as usize] + ax);
            v[(i) as usize] = (v[(i) as usize] + ay);
        }
        for k in 0i64..n {
            x[(k) as usize] = (x[(k) as usize] + (0.001 * u[(k) as usize]));
            y[(k) as usize] = (y[(k) as usize] + (0.001 * v[(k) as usize]));
        }
    }
    let mut s: f64 = 0.0;
    for i in 0i64..n {
        s = (s + (((x[(i) as usize] * x[(i) as usize]) + (y[(i) as usize] * y[(i) as usize])) * (((i + 1)) as f64)));
    }
    return s;
}

fn main(){
    let a:Vec<String>=std::env::args().collect();
    let base:i64=a[1].parse().unwrap();
    let rounds:i64=a[2].parse().unwrap();
    for trial in 0..rounds {
        let seed=base+trial;
        let t=Instant::now();
        let answer=kernel(seed);
        let elapsed=t.elapsed().as_nanos();
        println!("{} {} {}",seed,answer,elapsed);
    }
}
