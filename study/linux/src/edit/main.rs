#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut n: i64 = 960;
    let mut row = vec![0i64; ((n + 1)) as usize];
    for k in 0i64..(n + 1) {
        row[(k) as usize] = k;
    }
    for i in 1i64..(n + 1) {
        let mut last: i64 = (i - 1);
        row[(0) as usize] = i;
        let mut x: i64 = (((i * i) + (seed * i)) % 23);
        for j in 1i64..(n + 1) {
            let mut old: i64 = row[(j) as usize];
            let mut cost: i64 = last;
            if (x != (((j * 73) + (j * j)) % 23)) {
                cost = (cost + 1);
            }
            if ((row[((j - 1)) as usize] + 1) < cost) {
                cost = (row[((j - 1)) as usize] + 1);
            }
            if ((old + 1) < cost) {
                cost = (old + 1);
            }
            row[(j) as usize] = cost;
            last = old;
        }
    }
    return ((row[(n) as usize]) as f64);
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
