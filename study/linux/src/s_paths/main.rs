#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn part(seed: i64, shard: i64) -> f64 {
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

fn kernel(seed: i64) -> f64 {
    return (((part(seed, 0) + part(seed, 1)) + part(seed, 2)) + part(seed, 3));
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
