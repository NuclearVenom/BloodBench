#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut n: i64 = 96;
    let mut u = vec![0.0f64; ((n * n)) as usize];
    let mut old = vec![0.0f64; ((n * n)) as usize];
    let mut nxt = vec![0.0f64; ((n * n)) as usize];
    u[((((45 * n) + seed) + 32)) as usize] = 1.0;
    u[(((52 * n) + 52)) as usize] = 0.5;
    for t in 0i64..100 {
        for i in 1i64..(n - 1) {
            for j in 1i64..(n - 1) {
                let mut p: i64 = ((i * n) + j);
                let mut lap: f64 = ((((u[((p - 1)) as usize] + u[((p + 1)) as usize]) + u[((p - n)) as usize]) + u[((p + n)) as usize]) - (4.0 * u[(p) as usize]));
                nxt[(p) as usize] = (((1.996 * u[(p) as usize]) - (0.996 * old[(p) as usize])) + (0.21 * lap));
            }
        }
        for k in 0i64..(n * n) {
            old[(k) as usize] = u[(k) as usize];
            u[(k) as usize] = nxt[(k) as usize];
        }
    }
    let mut s: f64 = 0.0;
    for i in 0i64..(n * n) {
        s = (s + ((u[(i) as usize] * u[(i) as usize]) * (((1 + (i % 37))) as f64)));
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
