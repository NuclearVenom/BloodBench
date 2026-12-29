#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut n: i64 = 1024;
    let mut a = vec![0.0f64; ((n * n)) as usize];
    let mut b = vec![0.0f64; ((n * n)) as usize];
    for i in 0i64..(n * n) {
        a[(i) as usize] = (((((i * seed) + 3) % 257)) as f64);
    }
    for tr in 0i64..32 {
        for tc in 0i64..32 {
            for i in (tr * 32)..((tr * 32) + 32) {
                for j in (tc * 32)..((tc * 32) + 32) {
                    b[(((j * n) + i)) as usize] = a[(((i * n) + j)) as usize];
                }
            }
        }
    }
    let mut total: f64 = 0.0;
    for i in 0i64..(n * n) {
        total = (total + (b[(i) as usize] * ((((i % 29) + 1)) as f64)));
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
