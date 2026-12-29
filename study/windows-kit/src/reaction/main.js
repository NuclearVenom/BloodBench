"use strict";

function kernel(seed) {
    let n = 80;
    let u = new Float64Array((n * n));
    let v = new Float64Array((n * n));
    let a = new Float64Array((n * n));
    let b = new Float64Array((n * n));
    for (let i = 0; i < (n * n); ++i) {
        u[i] = 1.0;
        if (((i % n) > 30) && ((i % n) < 50) && (Math.trunc((i / n)) > 30) && (Math.trunc((i / n)) < 50)) {
            u[i] = 0.5;
            v[i] = (0.23 + (Number(((i * seed) % 17)) * 0.002));
        }
    }
    for (let t = 0; t < 80; ++t) {
        for (let y = 1; y < (n - 1); ++y) {
            for (let x = 1; x < (n - 1); ++x) {
                let j = ((y * n) + x);
                let du = ((((u[(j - 1)] + u[(j + 1)]) + u[(j - n)]) + u[(j + n)]) - (4.0 * u[j]));
                let dv = ((((v[(j - 1)] + v[(j + 1)]) + v[(j - n)]) + v[(j + n)]) - (4.0 * v[j]));
                let z = ((u[j] * v[j]) * v[j]);
                a[j] = (((u[j] + (0.16 * du)) - z) + (0.035 * (1.0 - u[j])));
                b[j] = (((v[j] + (0.08 * dv)) + z) - (0.097 * v[j]));
            }
        }
        for (let y = 1; y < (n - 1); ++y) {
            for (let x = 1; x < (n - 1); ++x) {
                let j = ((y * n) + x);
                u[j] = a[j];
                v[j] = b[j];
            }
        }
    }
    let s = 0.0;
    for (let i = 0; i < (n * n); ++i) {
        s = (s + (v[i] * Number((1 + (i % 43)))));
    }
    return s;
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
