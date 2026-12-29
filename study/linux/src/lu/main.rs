#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut n: i64 = 192;
    let mut a = vec![0.0f64; ((n * n)) as usize];
    let mut b = vec![0.0f64; (n) as usize];
    for i in 0i64..n {
        b[(i) as usize] = (((i + seed)) as f64);
        for j in 0i64..n {
            a[(((i * n) + j)) as usize] = ((((((((i * 37) + (j * 23)) + seed) % 29) - 14)) as f64) / 32.0);
        }
        a[(((i * n) + i)) as usize] = (a[(((i * n) + i)) as usize] + 120.0);
    }
    for k in 0i64..n {
        for i in (k + 1)..n {
            let mut q: f64 = (a[(((i * n) + k)) as usize] / a[(((k * n) + k)) as usize]);
            a[(((i * n) + k)) as usize] = q;
            b[(i) as usize] = (b[(i) as usize] - (q * b[(k) as usize]));
            for j in (k + 1)..n {
                a[(((i * n) + j)) as usize] = (a[(((i * n) + j)) as usize] - (q * a[(((k * n) + j)) as usize]));
            }
        }
    }
    let mut s: f64 = 0.0;
    for t in 0i64..n {
        let mut i: i64 = ((n - t) - 1);
        for j in (i + 1)..n {
            b[(i) as usize] = (b[(i) as usize] - (a[(((i * n) + j)) as usize] * b[(j) as usize]));
        }
        b[(i) as usize] = (b[(i) as usize] / a[(((i * n) + i)) as usize]);
        s = (s + (b[(i) as usize] * (((i + 1)) as f64)));
    }
    return s;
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
