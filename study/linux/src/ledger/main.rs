#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

struct State { x:i64, y:i64, z:i64 }
impl State {
    fn step(&mut self, amount: i64) -> i64 {
        if ((self.x + amount) >= 0) {
            self.x = (self.x + amount);
            self.y = (self.y + 1);
            return amount;
        }
        self.z = (self.z + 1);
        return 0;
    }
}

fn kernel(seed: i64) -> f64 {
    let mut a = State { x: 1000, y: 0, z: 0 };
    let mut b = State { x: 1000, y: 0, z: 0 };
    let mut s: i64 = 0;
    for i in 0i64..450000 {
        let mut paid: i64 = a.step((-((i * seed) % 97)));
        b.step((-paid));
        let mut back: i64 = b.step((-((i + seed) % 89)));
        a.step((-back));
        s = ((s + a.x) + (3 * b.x));
    }
    return ((((((s + (a.z * 7)) + b.z) + a.y) + b.y)) as f64);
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
