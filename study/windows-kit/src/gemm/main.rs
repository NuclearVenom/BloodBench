#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut n: i64 = 128;
    let mut a = vec![0.0f64; ((n * n)) as usize];
    let mut b = vec![0.0f64; ((n * n)) as usize];
    let mut c = vec![0.0f64; ((n * n)) as usize];
    for i in 0i64..(n * n) {
        a[(i) as usize] = (((((((i * 7) + seed) % 53) - 26)) as f64) / 32.0);
        b[(i) as usize] = (((((((i * 11) + seed) % 37) - 18)) as f64) / 32.0);
    }
    for i in 0i64..n {
        for k in 0i64..n {
            let mut v: f64 = a[(((i * n) + k)) as usize];
            for j in 0i64..n {
                c[(((i * n) + j)) as usize] = (c[(((i * n) + j)) as usize] + (v * b[(((k * n) + j)) as usize]));
            }
        }
    }
    let mut total: f64 = 0.0;
    for i in 0i64..(n * n) {
        total = (total + (c[(i) as usize] * (((1 + (i % 17))) as f64)));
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
