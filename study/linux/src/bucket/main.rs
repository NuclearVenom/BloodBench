#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

struct State { x:i64, y:i64, z:i64 }
impl State {
    fn step(&mut self, qty: i64) -> i64 {
        self.x = (self.x + self.y);
        if (self.x > self.z) {
            self.x = self.z;
        }
        if (qty > self.x) {
            return 0;
        }
        self.x = (self.x - qty);
        return qty;
    }
}

fn kernel(seed: i64) -> f64 {
    let mut first = State { x: 0, y: 13, z: 120 };
    let mut second = State { x: 0, y: 11, z: 79 };
    let mut s: i64 = 0;
    for i in 0i64..800000 {
        let mut v: i64 = first.step(((i * seed) % 41));
        s = ((s + second.step(v)) + second.x);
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
