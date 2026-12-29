#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64, shard: i64) -> f64 {
    let mut s: i64 = 0;
    for j in (shard * 50)..((shard * 50) + 50) {
        for i in 0i64..320 {
            let mut a: f64 = (((((i - 208)) as f64) / 102.0) + (((seed) as f64) * 0.0001));
            let mut b: f64 = ((((j - 100)) as f64) / 102.0);
            let mut x: f64 = 0.0;
            let mut y: f64 = 0.0;
            let mut k: i64 = 0;
            while ((k < 80) && (((x * x) + (y * y)) < 4.0)) {
                let mut u: f64 = (((x * x) - (y * y)) + a);
                y = (((2.0 * x) * y) + b);
                x = u;
                k = (k + 1);
            }
            s = (s + k);
        }
    }
    return ((s) as f64);
}

fn run(seed:i64) -> f64 {
    let jobs:Vec<_>=(0..4).map(|k|std::thread::spawn(move||kernel(seed,k))).collect();
    jobs.into_iter().map(|t|t.join().unwrap()).sum()
}
fn main(){
    let a:Vec<String>=std::env::args().collect();
    let base:i64=a[1].parse().unwrap();
    let rounds:i64=a[2].parse().unwrap();
    for trial in 0..rounds {
        let seed=base+trial;
        let t=Instant::now();
        let answer=run(seed);
        let elapsed=t.elapsed().as_nanos();
        println!("{} {} {}",seed,answer,elapsed);
    }
}
