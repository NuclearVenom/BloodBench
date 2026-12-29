"use strict";
const ui=require('koffi').load('./libscreen.so').func('int64_t screen_ui(int64_t,int64_t,int64_t,int64_t,int64_t,int64_t)');

function kernel(seed) {
    ui(0, 0, 0, 0, 0, 0);
    let a = new Float64Array(240);
    for (let frame = 0; frame < 100; ++frame) {
        let pos = ui(3, (((frame * 37) + (seed * 7)) % 240), 0, 0, 0, 0);
        let px = (28 + (22 * (pos % 20)));
        let py = (36 + (22 * Math.trunc((pos / 20))));
        ui(1, 0, 0, 480, 320, 1186348);
        for (let i = 0; i < 240; ++i) {
            let x = (20 + (22 * (i % 20)));
            let y = (28 + (22 * Math.trunc((i / 20))));
            if ((x <= px) && (px < (x + 19)) && (y <= py) && (py < (y + 19))) {
                a[i] = (1 - a[i]);
            }
            let c = 2376531;
            if (a[i] == 1) {
                c = 5684154;
            }
            ui(1, x, y, 19, 19, c);
        }
        if ((frame + 1) < 100) {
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
