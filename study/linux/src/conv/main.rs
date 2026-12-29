#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut x = vec![0.0f64; ((128 * 128)) as usize];
    let mut w = vec![0.0f64; (72) as usize];
    for i in 0i64..(128 * 128) {
        x[(i) as usize] = ((((((i * seed) + (i / 127)) % 251)) as f64) / 256.0);
    }
    for k in 0i64..72 {
        w[(k) as usize] = (((((((k * 31) + seed) % 17) - 8)) as f64) / 16.0);
    }
    let mut total: f64 = 0.0;
    for c in 0i64..8 {
        let mut channel: f64 = 0.0;
        for i in 0i64..126 {
            for j in 0i64..126 {
                let mut z: f64 = 0.01;
                for u in 0i64..3 {
                    for v in 0i64..3 {
                        z = (z + (x[(((((i + u) * 128) + j) + v)) as usize] * w[((((c * 9) + (u * 3)) + v)) as usize]));
                    }
                }
                if (z > 0.0) {
                    channel = (channel + z);
                }
            }
        }
        total = (total + (channel * (((c + 1)) as f64)));
    }
    return total;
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
