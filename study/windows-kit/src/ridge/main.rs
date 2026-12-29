#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut x = vec![0.0f64; (16384) as usize];
    let mut y = vec![0.0f64; (1024) as usize];
    let mut w = vec![0.0f64; (16) as usize];
    let mut g = vec![0.0f64; (16) as usize];
    for i in 0i64..1024 {
        for j in 0i64..16 {
            x[(((i * 16) + j)) as usize] = (((((((i * (17 + (j * seed))) + j) % 211) - 105)) as f64) / 128.0);
        }
        y[(i) as usize] = (((1.3 * x[((i * 16)) as usize]) - (0.7 * x[(((i * 16) + 3)) as usize])) + x[(((i * 16) + 7)) as usize]);
    }
    let mut loss: f64 = 0.0;
    for t in 0i64..48 {
        loss = 0.0;
        for j in 0i64..16 {
            g[(j) as usize] = 0.0;
        }
        for i in 0i64..1024 {
            let mut e: f64 = (-y[(i) as usize]);
            for j in 0i64..16 {
                e = (e + (x[(((i * 16) + j)) as usize] * w[(j) as usize]));
            }
            loss = (loss + (e * e));
            for j in 0i64..16 {
                g[(j) as usize] = (g[(j) as usize] + (x[(((i * 16) + j)) as usize] * e));
            }
        }
        for j in 0i64..16 {
            w[(j) as usize] = (w[(j) as usize] - (0.7 * ((g[(j) as usize] / 1024.0) + (0.006 * w[(j) as usize]))));
        }
    }
    return (loss + w[(3) as usize]);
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
