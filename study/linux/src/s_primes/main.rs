#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn part(seed: i64, shard: i64) -> f64 {
    let mut lo: i64 = ((9000000 + (shard * 8000)) + (seed * 997));
    let mut s: i64 = 0;
    for i in lo..(lo + 8000) {
        if ((i % 2) == 1) {
            let mut d: i64 = 3;
            while (((d * d) <= i) && ((i % d) != 0)) {
                d = (d + 2);
            }
            if ((d * d) > i) {
                s = (s + i);
            }
        }
    }
    return ((s) as f64);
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
