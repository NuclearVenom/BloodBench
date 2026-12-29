#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;
extern "C" { fn screen_ui(o:i64,x:i64,y:i64,w:i64,h:i64,c:i64)->i64; }
fn call_ui(o:i64,x:i64,y:i64,w:i64,h:i64,c:i64)->i64 { unsafe { screen_ui(o,x,y,w,h,c) } }

fn kernel(seed: i64) -> f64 {
    call_ui(0, 0, 0, 0, 0, 0);
    let mut top: i64 = 0;
    for frame in 0i64..150 {
        let mut delta: i64 = call_ui(3, ((frame + seed) % 19), 0, 0, 0, 0);
        top = ((top + delta) % 9990);
        call_ui(1, 0, 0, 480, 320, 1186348);
        for i in 0i64..10 {
            let mut y: i64 = (10 + (30 * i));
            let mut row: i64 = (top + i);
            let mut c: i64 = 2376531;
            if (i == (frame % 10)) {
                c = 4087140;
            }
            call_ui(1, 14, y, 444, 27, c);
            call_ui(1, 25, (y + 8), (50 + (row % 109)), 10, 13163243);
            call_ui(1, 218, (y + 10), 215, 6, 1186348);
            call_ui(1, 218, (y + 10), ((row * 53) % 215), 6, 5684154);
        }
        call_ui(1, 465, (8 + ((top * 270) / 10000)), 5, 30, 16343893);
        if ((frame + 1) < 150) {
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
