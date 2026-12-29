#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut pixels = vec![0i64; ((256 * 168)) as usize];
    let mut zbuf = vec![0.0f64; ((256 * 168)) as usize];
    for j in 0i64..480 {
        for i in 0i64..640 {
            let mut x: f64 = ((((i - 320)) as f64) * 0.014);
            let mut z: f64 = (2.0 + (((j) as f64) * 0.012));
            let mut u: f64 = ((x + 1.1) + ((((seed % 5)) as f64) * 0.1));
            let mut v: f64 = (x - 1.3);
            let mut h: f64 = ((1.9 / ((1.0 + (u * u)) + ((z - 5.5) * (z - 5.5)))) + (1.4 / ((1.0 + (v * v)) + ((z - 4.2) * (z - 4.2)))));
            let mut xx: i64 = (128 + ((((160.0 * x) / z)) as i64));
            let mut yy: i64 = (62 + ((((160.0 * (1.3 - h)) / z)) as i64));
            if ((xx >= 0) && (xx < 256) && (yy >= 0) && (yy < 168)) {
                let mut off: i64 = ((yy * 256) + xx);
                if ((zbuf[(off) as usize] == 0.0) || (z < zbuf[(off) as usize])) {
                    zbuf[(off) as usize] = z;
                    pixels[(off) as usize] = ((((100.0 + (78.0 * h)) - (9.0 * z))) as i64);
                }
            }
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
