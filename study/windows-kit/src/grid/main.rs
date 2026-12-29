#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;
extern "C" { fn screen_ui(o:i64,x:i64,y:i64,w:i64,h:i64,c:i64)->i64; }
fn call_ui(o:i64,x:i64,y:i64,w:i64,h:i64,c:i64)->i64 { unsafe { screen_ui(o,x,y,w,h,c) } }

fn kernel(seed: i64) -> f64 {
    call_ui(0, 0, 0, 0, 0, 0);
    let mut a = vec![0i64; (240) as usize];
    for frame in 0i64..100 {
        let mut pos: i64 = call_ui(3, (((frame * 37) + (seed * 7)) % 240), 0, 0, 0, 0);
        let mut px: i64 = (28 + (22 * (pos % 20)));
        let mut py: i64 = (36 + (22 * (pos / 20)));
        call_ui(1, 0, 0, 480, 320, 1186348);
        for i in 0i64..240 {
            let mut x: i64 = (20 + (22 * (i % 20)));
            let mut y: i64 = (28 + (22 * (i / 20)));
            if ((x <= px) && (px < (x + 19)) && (y <= py) && (py < (y + 19))) {
                a[(i) as usize] = (1 - a[(i) as usize]);
            }
            let mut c: i64 = 2376531;
            if (a[(i) as usize] == 1) {
                c = 5684154;
            }
            call_ui(1, x, y, 19, 19, c);
        }
        if ((frame + 1) < 100) {
            call_ui(2, 0, 0, 0, 0, 0);
        }
    }
    return ((call_ui(4, 0, 0, 0, 0, 0)) as f64);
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
