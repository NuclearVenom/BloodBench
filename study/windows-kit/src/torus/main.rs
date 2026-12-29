#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut pixels = vec![0i64; ((192 * 128)) as usize];
    for j in 0i64..128 {
        for i in 0i64..192 {
            let mut dx: f64 = ((((i - 96)) as f64) / 128.0);
            let mut dy: f64 = ((((j - 64)) as f64) / 128.0);
            let mut depth: f64 = 1.0;
            let mut color: i64 = (15 + (j / 6));
            for k in 0i64..36 {
                let mut a: f64 = ((depth * dx) - ((((seed - 9)) as f64) * 0.012));
                let mut b: f64 = (((depth * dy) * 0.8) + ((depth - 3.0) * 0.6));
                let mut c: f64 = (((depth * dy) * 0.6) - ((depth - 3.0) * 0.8));
                let mut q: f64 = ((((a * a) + (b * b))).sqrt() - 0.86);
                let mut dist: f64 = ((((q * q) + (c * c))).sqrt() - 0.27);
                if (dist < 0.001) {
                    color = (245 - (5 * k));
                    break;
                }
                depth = (depth + (dist * 0.75));
                if (depth > 5.0) {
                    break;
                }
            }
            pixels[(((j * 192) + i)) as usize] = color;
        }
    }
    let mut s: i64 = 0;
    for p in 0i64..(192 * 128) {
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
