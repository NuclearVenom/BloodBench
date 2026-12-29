"use strict";
const ui=require('koffi').load('./libscreen.so').func('int64_t screen_ui(int64_t,int64_t,int64_t,int64_t,int64_t,int64_t)');

function kernel(seed) {
    ui(0, 0, 0, 0, 0, 0);
    let top = 0;
    for (let frame = 0; frame < 150; ++frame) {
        let delta = ui(3, ((frame + seed) % 19), 0, 0, 0, 0);
        top = ((top + delta) % 9990);
        ui(1, 0, 0, 480, 320, 1186348);
        for (let i = 0; i < 10; ++i) {
            let y = (10 + (30 * i));
            let row = (top + i);
            let c = 2376531;
            if (i == (frame % 10)) {
                c = 4087140;
            }
            ui(1, 14, y, 444, 27, c);
            ui(1, 25, (y + 8), (50 + (row % 109)), 10, 13163243);
            ui(1, 218, (y + 10), 215, 6, 1186348);
            ui(1, 218, (y + 10), ((row * 53) % 215), 6, 5684154);
        }
        ui(1, 465, (8 + Math.trunc(((top * 270) / 10000))), 5, 30, 16343893);
        if ((frame + 1) < 150) {
            ui(2, 0, 0, 0, 0, 0);
        }
    }
    return Number(ui(4, 0, 0, 0, 0, 0));
}

(async()=>{
    const base=Number(process.argv[2]), rounds=Number(process.argv[3]);
    for(let trial=0;trial<rounds;trial++){
        const seed=base+trial;
        const t=process.hrtime.bigint();
        const answer=kernel(seed);
        const elapsed=process.hrtime.bigint()-t;
        console.log(seed,answer,Number(elapsed));
    }
})();
