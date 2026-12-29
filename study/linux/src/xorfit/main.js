"use strict";

function kernel(seed) {
    let a = new Float64Array(8);
    let b = new Float64Array(8);
    let c = new Float64Array(8);
    let w = new Float64Array(8);
    let h = new Float64Array(8);
    let g = new Float64Array(8);
    let bias = 0.0;
    for (let j = 0; j < 8; ++j) {
        a[j] = (Number((((seed + (j * 17)) % 37) - 18)) / 32.0);
        b[j] = (Number((((seed + (j * 13)) % 29) - 14)) / 32.0);
        c[j] = (Number((((seed + (j * 3)) % 17) - 8)) / 32.0);
        w[j] = (Number((((seed + (j * 11)) % 23) - 11)) / 32.0);
    }
    let loss = 0.0;
    for (let epoch = 0; epoch < 4000; ++epoch) {
        loss = 0.0;
        for (let i = 0; i < 4; ++i) {
            let x = Number((i % 2));
            let y = Number(Math.trunc((i / 2)));
            let target = ((x + y) - ((2.0 * x) * y));
            let pred = bias;
            for (let j = 0; j < 8; ++j) {
                let z = (((a[j] * x) + (b[j] * y)) + c[j]);
                let mag = z;
                if (z < 0.0) {
                    mag = (-z);
                }
                g[j] = (1.0 / (1.0 + mag));
                h[j] = (z * g[j]);
                pred = (pred + (w[j] * h[j]));
            }
            let err = (pred - target);
            loss = (loss + (err * err));
            for (let j = 0; j < 8; ++j) {
                let delta = ((((0.045 * err) * w[j]) * g[j]) * g[j]);
                a[j] = (a[j] - (delta * x));
                b[j] = (b[j] - (delta * y));
                c[j] = (c[j] - delta);
                w[j] = (w[j] - ((0.045 * err) * h[j]));
            }
            bias = (bias - (0.045 * err));
        }
    }
    return (((loss * 100000.0) + w[0]) + a[3]);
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
