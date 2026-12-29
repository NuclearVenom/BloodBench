"use strict";

function kernel(seed) {
    let n = 96;
    let u = new Float64Array((n * n));
    let old = new Float64Array((n * n));
    let nxt = new Float64Array((n * n));
    u[(((45 * n) + seed) + 32)] = 1.0;
    u[((52 * n) + 52)] = 0.5;
    for (let t = 0; t < 100; ++t) {
        for (let i = 1; i < (n - 1); ++i) {
            for (let j = 1; j < (n - 1); ++j) {
                let p = ((i * n) + j);
                let lap = ((((u[(p - 1)] + u[(p + 1)]) + u[(p - n)]) + u[(p + n)]) - (4.0 * u[p]));
                nxt[p] = (((1.996 * u[p]) - (0.996 * old[p])) + (0.21 * lap));
            }
        }
        for (let k = 0; k < (n * n); ++k) {
            old[k] = u[k];
            u[k] = nxt[k];
        }
    }
    let s = 0.0;
    for (let i = 0; i < (n * n); ++i) {
        s = (s + ((u[i] * u[i]) * Number((1 + (i % 37)))));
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
