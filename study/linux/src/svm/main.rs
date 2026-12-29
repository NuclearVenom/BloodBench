#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut x = vec![0.0f64; (24576) as usize];
    let mut y = vec![0.0f64; (2048) as usize];
    let mut w = vec![0.0f64; (12) as usize];
    for i in 0i64..2048 {
        for j in 0i64..12 {
            x[(((i * 12) + j)) as usize] = (((((((i * ((j * seed) + 13)) + (j * 5)) % 223) - 111)) as f64) / 128.0);
        }
        y[(i) as usize] = 1.0;
        if ((x[((i * 12)) as usize] + (0.4 * x[(((i * 12) + 2)) as usize])) < x[(((i * 12) + 3)) as usize]) {
            y[(i) as usize] = (-1.0);
        }
    }
    let mut loss: f64 = 0.0;
    for epoch in 0i64..20 {
        loss = 0.0;
        for i in 0i64..2048 {
            let mut dot: f64 = 0.0;
            for j in 0i64..12 {
                dot = (dot + (w[(j) as usize] * x[(((i * 12) + j)) as usize]));
            }
            let mut scale: f64 = 0.0;
            if ((y[(i) as usize] * dot) < 1.0) {
                loss = ((loss + 1.0) - (y[(i) as usize] * dot));
                scale = (0.015 * y[(i) as usize]);
            }
            for j in 0i64..12 {
                w[(j) as usize] = ((w[(j) as usize] * 0.99997) + (scale * x[(((i * 12) + j)) as usize]));
            }
        }
    }
    return (loss + w[(0) as usize]);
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
