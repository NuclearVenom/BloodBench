"use strict";

function kernel(seed) {
    let x = new Float64Array(24576);
    let y = new Float64Array(2048);
    let w = new Float64Array(12);
    for (let i = 0; i < 2048; ++i) {
        for (let j = 0; j < 12; ++j) {
            x[((i * 12) + j)] = (Number(((((i * ((j * seed) + 13)) + (j * 5)) % 223) - 111)) / 128.0);
        }
        y[i] = 1.0;
        if ((x[(i * 12)] + (0.4 * x[((i * 12) + 2)])) < x[((i * 12) + 3)]) {
            y[i] = (-1.0);
        }
    }
    let loss = 0.0;
    for (let epoch = 0; epoch < 20; ++epoch) {
        loss = 0.0;
        for (let i = 0; i < 2048; ++i) {
            let dot = 0.0;
            for (let j = 0; j < 12; ++j) {
                dot = (dot + (w[j] * x[((i * 12) + j)]));
            }
            let scale = 0.0;
            if ((y[i] * dot) < 1.0) {
                loss = ((loss + 1.0) - (y[i] * dot));
                scale = (0.015 * y[i]);
            }
            for (let j = 0; j < 12; ++j) {
                w[j] = ((w[j] * 0.99997) + (scale * x[((i * 12) + j)]));
            }
        }
    }
    return (loss + w[0]);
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
