#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn fib(n: i64) -> i64 {
    if (n < 2) {
        return n;
    }
    return (fib((n - 1)) + fib((n - 2)));
}

fn kernel(seed: i64) -> f64 {
    return ((fib((29 + (seed % 2)))) as f64);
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
