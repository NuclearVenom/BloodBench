"use strict";
const ui=require('koffi').load('./libscreen.so').func('int64_t screen_ui(int64_t,int64_t,int64_t,int64_t,int64_t,int64_t)');

function kernel(seed) {
    ui(0, 0, 0, 0, 0, 0);
    let sel = 0;
    for (let frame = 0; frame < 120; ++frame) {
        let ev = ui(3, ((frame * seed) % 48), 0, 0, 0, 0);
        sel = (((sel + ev) + 1) % 48);
        ui(1, 0, 0, 480, 320, 1186348);
        ui(1, 22, 18, 132, 12, 14081776);
        ui(1, 22, 42, 423, 2, 3753315);
        for (let i = 0; i < 48; ++i) {
            let h = (24 + (((((i * 17) + frame) + seed) % 37) * 5));
            let color = 3771057;
            if (i == sel) {
                color = 16343893;
            }
            ui(1, (24 + (i * 9)), (274 - h), 7, h, color);
        }
        if ((frame + 1) < 120) {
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
