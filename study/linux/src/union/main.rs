#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut n: i64 = 60000;
    let mut parent = vec![0i64; (n) as usize];
    let mut size = vec![0i64; (n) as usize];
    for i in 0i64..n {
        parent[(i) as usize] = i;
        size[(i) as usize] = 1;
    }
    let mut x: i64 = seed;
    let mut s: i64 = 0;
    for t in 0i64..200000 {
        x = ((x * 48271) % 2147483647);
        let mut u: i64 = (x % n);
        x = ((x * 48271) % 2147483647);
        let mut v: i64 = (x % n);
        while (u != parent[(u) as usize]) {
            parent[(u) as usize] = parent[(parent[(u) as usize]) as usize];
            u = parent[(u) as usize];
        }
        while (v != parent[(v) as usize]) {
            parent[(v) as usize] = parent[(parent[(v) as usize]) as usize];
            v = parent[(v) as usize];
        }
        if (u != v) {
            if (size[(u) as usize] < size[(v) as usize]) {
                let mut tmp: i64 = u;
                u = v;
                v = tmp;
            }
            parent[(v) as usize] = u;
            size[(u) as usize] = (size[(u) as usize] + size[(v) as usize]);
        }
        s = (s + size[(u) as usize]);
    }
    return ((s) as f64);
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
