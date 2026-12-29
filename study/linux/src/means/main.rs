#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut x = vec![0.0f64; (4096) as usize];
    let mut y = vec![0.0f64; (4096) as usize];
    let mut a = vec![0.0f64; (8) as usize];
    let mut b = vec![0.0f64; (8) as usize];
    let mut u = vec![0.0f64; (8) as usize];
    let mut v = vec![0.0f64; (8) as usize];
    let mut count = vec![0i64; (8) as usize];
    let mut state: i64 = seed;
    for i in 0i64..4096 {
        state = ((state * 48271) % 2147483647);
        x[(i) as usize] = ((((state % 4096)) as f64) / 4096.0);
        state = ((state * 48271) % 2147483647);
        y[(i) as usize] = ((((state % 4096)) as f64) / 4096.0);
    }
    for j in 0i64..8 {
        a[(j) as usize] = x[(j) as usize];
        b[(j) as usize] = y[(j) as usize];
    }
    let mut loss: f64 = 0.0;
    for t in 0i64..24 {
        loss = 0.0;
        for j in 0i64..8 {
            u[(j) as usize] = 0.0;
            v[(j) as usize] = 0.0;
            count[(j) as usize] = 0;
        }
        for i in 0i64..4096 {
            let mut best: f64 = 9.0;
            let mut which: i64 = 0;
            for j in 0i64..8 {
                let mut dx: f64 = (a[(j) as usize] - x[(i) as usize]);
                let mut dy: f64 = (b[(j) as usize] - y[(i) as usize]);
                let mut z: f64 = ((dx * dx) + (dy * dy));
                if (z < best) {
                    best = z;
                    which = j;
                }
            }
            loss = (loss + best);
            u[(which) as usize] = (u[(which) as usize] + x[(i) as usize]);
            v[(which) as usize] = (v[(which) as usize] + y[(i) as usize]);
            count[(which) as usize] = (count[(which) as usize] + 1);
        }
        for j in 0i64..8 {
            if (count[(j) as usize] > 0) {
                a[(j) as usize] = (u[(j) as usize] / ((count[(j) as usize]) as f64));
                b[(j) as usize] = (v[(j) as usize] / ((count[(j) as usize]) as f64));
            }
        }
    }
    return ((loss + a[(0) as usize]) + b[(1) as usize]);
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
