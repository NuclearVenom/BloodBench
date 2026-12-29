#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut w = vec![0.0f64; (1024) as usize];
    let mut h = vec![0.0f64; (32) as usize];
    let mut nxt = vec![0.0f64; (32) as usize];
    for i in 0i64..1024 {
        w[(i) as usize] = (((((((i * 13) + seed) % 31) - 15)) as f64) / 96.0);
    }
    let mut total: f64 = 0.0;
    for t in 0i64..1200 {
        let mut x: f64 = ((((((t * seed) % 79) - 39)) as f64) / 40.0);
        for i in 0i64..32 {
            let mut z: f64 = ((x * (((i + 1)) as f64)) * 0.03125);
            for j in 0i64..32 {
                z = (z + (w[(((i * 32) + j)) as usize] * h[(j) as usize]));
            }
            let mut mag: f64 = z;
            if (z < 0.0) {
                mag = (-z);
            }
            nxt[(i) as usize] = (z / (1.0 + mag));
        }
        for j in 0i64..32 {
            h[(j) as usize] = nxt[(j) as usize];
            total = (total + (h[(j) as usize] * h[(j) as usize]));
        }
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
