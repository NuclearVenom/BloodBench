#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut n: i64 = 80;
    let mut u = vec![0.0f64; ((n * n)) as usize];
    let mut v = vec![0.0f64; ((n * n)) as usize];
    let mut a = vec![0.0f64; ((n * n)) as usize];
    let mut b = vec![0.0f64; ((n * n)) as usize];
    for i in 0i64..(n * n) {
        u[(i) as usize] = 1.0;
        if (((i % n) > 30) && ((i % n) < 50) && ((i / n) > 30) && ((i / n) < 50)) {
            u[(i) as usize] = 0.5;
            v[(i) as usize] = (0.23 + (((((i * seed) % 17)) as f64) * 0.002));
        }
    }
    for t in 0i64..80 {
        for y in 1i64..(n - 1) {
            for x in 1i64..(n - 1) {
                let mut j: i64 = ((y * n) + x);
                let mut du: f64 = ((((u[((j - 1)) as usize] + u[((j + 1)) as usize]) + u[((j - n)) as usize]) + u[((j + n)) as usize]) - (4.0 * u[(j) as usize]));
                let mut dv: f64 = ((((v[((j - 1)) as usize] + v[((j + 1)) as usize]) + v[((j - n)) as usize]) + v[((j + n)) as usize]) - (4.0 * v[(j) as usize]));
                let mut z: f64 = ((u[(j) as usize] * v[(j) as usize]) * v[(j) as usize]);
                a[(j) as usize] = (((u[(j) as usize] + (0.16 * du)) - z) + (0.035 * (1.0 - u[(j) as usize])));
                b[(j) as usize] = (((v[(j) as usize] + (0.08 * dv)) + z) - (0.097 * v[(j) as usize]));
            }
        }
        for y in 1i64..(n - 1) {
            for x in 1i64..(n - 1) {
                let mut j: i64 = ((y * n) + x);
                u[(j) as usize] = a[(j) as usize];
                v[(j) as usize] = b[(j) as usize];
            }
        }
    }
    let mut s: f64 = 0.0;
    for i in 0i64..(n * n) {
        s = (s + (v[(i) as usize] * (((1 + (i % 43))) as f64)));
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
