#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

struct State { x:i64, y:i64, z:i64 }
impl State {
    fn step(&mut self, request: i64) -> i64 {
        if (self.z > 0) {
            self.z = (self.z - 1);
        }
        else {
            if (self.x == self.y) {
                self.y = request;
                self.z = 3;
            }
            else {
                if (self.x < self.y) {
                    self.x = (self.x + 1);
                }
                else {
                    self.x = (self.x - 1);
                }
            }
        }
        return ((self.x * 7) + self.z);
    }
}

fn kernel(seed: i64) -> f64 {
    let mut a = State { x: 0, y: 0, z: 0 };
    let mut b = State { x: 32, y: 32, z: 0 };
    let mut s: i64 = 0;
    for i in 0i64..700000 {
        s = ((s + a.step(((i * seed) % 37))) + b.step(((i + seed) % 37)));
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
