"use strict";

function kernel(seed) {
    let x = new Float64Array(4096);
    let y = new Float64Array(4096);
    let a = new Float64Array(8);
    let b = new Float64Array(8);
    let u = new Float64Array(8);
    let v = new Float64Array(8);
    let count = new Float64Array(8);
    let state = seed;
    for (let i = 0; i < 4096; ++i) {
        state = ((state * 48271) % 2147483647);
        x[i] = (Number((state % 4096)) / 4096.0);
        state = ((state * 48271) % 2147483647);
        y[i] = (Number((state % 4096)) / 4096.0);
    }
    for (let j = 0; j < 8; ++j) {
        a[j] = x[j];
        b[j] = y[j];
    }
    let loss = 0.0;
    for (let t = 0; t < 24; ++t) {
        loss = 0.0;
        for (let j = 0; j < 8; ++j) {
            u[j] = 0.0;
            v[j] = 0.0;
            count[j] = 0;
        }
        for (let i = 0; i < 4096; ++i) {
            let best = 9.0;
            let which = 0;
            for (let j = 0; j < 8; ++j) {
                let dx = (a[j] - x[i]);
                let dy = (b[j] - y[i]);
                let z = ((dx * dx) + (dy * dy));
                if (z < best) {
                    best = z;
                    which = j;
                }
            }
            loss = (loss + best);
            u[which] = (u[which] + x[i]);
            v[which] = (v[which] + y[i]);
            count[which] = (count[which] + 1);
        }
        for (let j = 0; j < 8; ++j) {
            if (count[j] > 0) {
                a[j] = (u[j] / Number(count[j]));
                b[j] = (v[j] / Number(count[j]));
            }
        }
    }
    return ((loss + a[0]) + b[1]);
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
