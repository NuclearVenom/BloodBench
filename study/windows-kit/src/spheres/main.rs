#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut pixels = vec![0i64; ((256 * 168)) as usize];
    for j in 0i64..168 {
        for i in 0i64..256 {
            let mut x: f64 = ((((i - 128)) as f64) / 165.0);
            let mut y: f64 = ((((j - 84)) as f64) / 165.0);
            let mut mag: f64 = (((x * x) + (y * y)) + 1.0);
            let mut best: f64 = 1000.0;
            let mut color: i64 = (25 + (j / 4));
            for k in 0i64..6 {
                let mut a: f64 = ((((((k % 3) - 1)) as f64) * 1.45) + ((((seed % 7)) as f64) * 0.018));
                let mut b: f64 = (((((2 * (k / 3)) - 1)) as f64) * 0.67);
                let mut c: f64 = (3.9 + (0.13 * ((k) as f64)));
                let mut dot: f64 = (((a * x) + (b * y)) + c);
                let mut disc: f64 = ((dot * dot) - (mag * ((((a * a) + (b * b)) + (c * c)) - 0.41)));
                if (disc > 0.0) {
                    let mut t: f64 = ((dot - (disc).sqrt()) / mag);
                    if (t < best) {
                        best = t;
                        let mut light: f64 = ((((a - (t * x)) * 0.45) + ((b - (t * y)) * 0.7)) + ((c - t) * 0.45));
                        if (light < 0.0) {
                            light = 0.0;
                        }
                        color = (58 + (((300.0 * light)) as i64));
                    }
                }
            }
            pixels[(((j * 256) + i)) as usize] = color;
        }
    }
    let mut s: i64 = 0;
    for p in 0i64..(256 * 168) {
        s = (s + (pixels[(p) as usize] * ((p % 127) + 1)));
    }
    return ((s) as f64);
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
