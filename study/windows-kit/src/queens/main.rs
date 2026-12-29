#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn search(cols: i64, left: i64, right: i64, allow: i64) -> i64 {
    if (cols == 2047) {
        return 1;
    }
    let mut slots: i64 = ((2047 ^ ((cols | left) | right)) & allow);
    let mut total: i64 = 0;
    while (slots > 0) {
        let mut bit: i64 = (slots & (-slots));
        slots = (slots - bit);
        total = (total + search((cols | bit), (((left | bit) << 1) & 2047), ((right | bit) >> 1), 2047));
    }
    return total;
}

fn kernel(seed: i64) -> f64 {
    return ((search(0, 0, 0, (2047 ^ (1 << (seed % 11))))) as f64);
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
