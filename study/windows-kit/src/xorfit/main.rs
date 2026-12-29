#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut a = vec![0.0f64; (8) as usize];
    let mut b = vec![0.0f64; (8) as usize];
    let mut c = vec![0.0f64; (8) as usize];
    let mut w = vec![0.0f64; (8) as usize];
    let mut h = vec![0.0f64; (8) as usize];
    let mut g = vec![0.0f64; (8) as usize];
    let mut bias: f64 = 0.0;
    for j in 0i64..8 {
        a[(j) as usize] = ((((((seed + (j * 17)) % 37) - 18)) as f64) / 32.0);
        b[(j) as usize] = ((((((seed + (j * 13)) % 29) - 14)) as f64) / 32.0);
        c[(j) as usize] = ((((((seed + (j * 3)) % 17) - 8)) as f64) / 32.0);
        w[(j) as usize] = ((((((seed + (j * 11)) % 23) - 11)) as f64) / 32.0);
    }
    let mut loss: f64 = 0.0;
    for epoch in 0i64..4000 {
        loss = 0.0;
        for i in 0i64..4 {
            let mut x: f64 = (((i % 2)) as f64);
            let mut y: f64 = (((i / 2)) as f64);
            let mut target: f64 = ((x + y) - ((2.0 * x) * y));
            let mut pred: f64 = bias;
            for j in 0i64..8 {
                let mut z: f64 = (((a[(j) as usize] * x) + (b[(j) as usize] * y)) + c[(j) as usize]);
                let mut mag: f64 = z;
                if (z < 0.0) {
                    mag = (-z);
                }
                g[(j) as usize] = (1.0 / (1.0 + mag));
                h[(j) as usize] = (z * g[(j) as usize]);
                pred = (pred + (w[(j) as usize] * h[(j) as usize]));
            }
            let mut err: f64 = (pred - target);
            loss = (loss + (err * err));
            for j in 0i64..8 {
                let mut delta: f64 = ((((0.045 * err) * w[(j) as usize]) * g[(j) as usize]) * g[(j) as usize]);
                a[(j) as usize] = (a[(j) as usize] - (delta * x));
                b[(j) as usize] = (b[(j) as usize] - (delta * y));
                c[(j) as usize] = (c[(j) as usize] - delta);
                w[(j) as usize] = (w[(j) as usize] - ((0.045 * err) * h[(j) as usize]));
            }
            bias = (bias - (0.045 * err));
        }
    }
    return (((loss * 100000.0) + w[(0) as usize]) + a[(3) as usize]);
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
