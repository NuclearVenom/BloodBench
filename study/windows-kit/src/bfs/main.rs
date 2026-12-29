#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut n: i64 = 150000;
    let mut dist = vec![0i64; (n) as usize];
    let mut q = vec![0i64; (n) as usize];
    q[(0) as usize] = seed;
    dist[(seed) as usize] = 1;
    let mut head: i64 = 0;
    let mut count: i64 = 1;
    let mut total: i64 = 0;
    while (head < count) {
        let mut u: i64 = q[(head) as usize];
        head = (head + 1);
        total = (total + (dist[(u) as usize] * (u + 1)));
        for k in 0i64..5 {
            let mut v: i64 = ((((u * (1 + (k * 12))) + 1) + (k * 7919)) % n);
            if (dist[(v) as usize] == 0) {
                dist[(v) as usize] = (dist[(u) as usize] + 1);
                q[(count) as usize] = v;
                count = (count + 1);
            }
        }
    }
    return ((total) as f64);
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
