"use strict";

function kernel(seed) {
    let x = new Float64Array(16384);
    let y = new Float64Array(1024);
    let w = new Float64Array(16);
    let g = new Float64Array(16);
    for (let i = 0; i < 1024; ++i) {
        for (let j = 0; j < 16; ++j) {
            x[((i * 16) + j)] = (Number(((((i * (17 + (j * seed))) + j) % 211) - 105)) / 128.0);
        }
        y[i] = (((1.3 * x[(i * 16)]) - (0.7 * x[((i * 16) + 3)])) + x[((i * 16) + 7)]);
    }
    let loss = 0.0;
    for (let t = 0; t < 48; ++t) {
        loss = 0.0;
        for (let j = 0; j < 16; ++j) {
            g[j] = 0.0;
        }
        for (let i = 0; i < 1024; ++i) {
            let e = (-y[i]);
            for (let j = 0; j < 16; ++j) {
                e = (e + (x[((i * 16) + j)] * w[j]));
            }
            loss = (loss + (e * e));
            for (let j = 0; j < 16; ++j) {
                g[j] = (g[j] + (x[((i * 16) + j)] * e));
            }
        }
        for (let j = 0; j < 16; ++j) {
            w[j] = (w[j] - (0.7 * ((g[j] / 1024.0) + (0.006 * w[j]))));
        }
    }
    return (loss + w[3]);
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
