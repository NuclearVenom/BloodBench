#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64, shard: i64) -> f64 {
    let mut state: i64 = (seed + (shard * 1009));
    let mut total: i64 = 0;
    for i in 0i64..5000 {
        let mut pos: i64 = 0;
        for j in 0i64..120 {
            state = ((state * 48271) % 2147483647);
            if ((state % 2) == 1) {
                pos = (pos + 1);
            }
            else {
                pos = (pos - 1);
            }
        }
        total = (total + (pos * pos));
    }
    return ((total) as f64);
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
