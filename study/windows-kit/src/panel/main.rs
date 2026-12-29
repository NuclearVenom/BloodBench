#![allow(unused_parens,unused_mut,unused_variables,unused_assignments)]
use std::time::Instant;
extern "C" { fn screen_ui(o:i64,x:i64,y:i64,w:i64,h:i64,c:i64)->i64; }
fn call_ui(o:i64,x:i64,y:i64,w:i64,h:i64,c:i64)->i64 { unsafe { screen_ui(o,x,y,w,h,c) } }

fn kernel(seed: i64) -> f64 {
    call_ui(0, 0, 0, 0, 0, 0);
    let mut sel: i64 = 0;
    for frame in 0i64..120 {
        let mut ev: i64 = call_ui(3, ((frame * seed) % 48), 0, 0, 0, 0);
        sel = (((sel + ev) + 1) % 48);
        call_ui(1, 0, 0, 480, 320, 1186348);
        call_ui(1, 22, 18, 132, 12, 14081776);
        call_ui(1, 22, 42, 423, 2, 3753315);
        for i in 0i64..48 {
            let mut h: i64 = (24 + (((((i * 17) + frame) + seed) % 37) * 5));
            let mut color: i64 = 3771057;
            if (i == sel) {
                color = 16343893;
            }
            call_ui(1, (24 + (i * 9)), (274 - h), 7, h, color);
        }
        if ((frame + 1) < 120) {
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
