#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;

fn kernel(seed: i64) -> f64 {
    let mut n: i64 = 45000;
    let mut a = vec![0i64; (n) as usize];
    let mut x: i64 = seed;
    for i in 0i64..n {
        x = ((48271 * x) % 2147483647);
        a[(i) as usize] = (x % 1000003);
    }
    for t in 0i64..(((n / 2) + n) - 1) {
        let mut top: i64 = (((n / 2) - 1) - t);
        let mut size: i64 = n;
        if (top < 0) {
            size = (n + top);
            top = 0;
            let mut tmp: i64 = a[(0) as usize];
            a[(0) as usize] = a[(size) as usize];
            a[(size) as usize] = tmp;
        }
        while (((top * 2) + 1) < size) {
            let mut c: i64 = ((top * 2) + 1);
            if (((c + 1) < size) && (a[((c + 1)) as usize] > a[(c) as usize])) {
                c = (c + 1);
            }
            if (a[(top) as usize] >= a[(c) as usize]) {
                break;
            }
            let mut v: i64 = a[(top) as usize];
            a[(top) as usize] = a[(c) as usize];
            a[(c) as usize] = v;
            top = c;
        }
    }
    let mut s: i64 = 0;
    for j in 0i64..n {
        s = (s + (a[(j) as usize] * (1 + (j % 31))));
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
