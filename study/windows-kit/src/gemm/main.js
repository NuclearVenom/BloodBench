"use strict";

function kernel(seed) {
    let n = 128;
    let a = new Float64Array((n * n));
    let b = new Float64Array((n * n));
    let c = new Float64Array((n * n));
    for (let i = 0; i < (n * n); ++i) {
        a[i] = (Number(((((i * 7) + seed) % 53) - 26)) / 32.0);
        b[i] = (Number(((((i * 11) + seed) % 37) - 18)) / 32.0);
    }
    for (let i = 0; i < n; ++i) {
        for (let k = 0; k < n; ++k) {
            let v = a[((i * n) + k)];
            for (let j = 0; j < n; ++j) {
                c[((i * n) + j)] = (c[((i * n) + j)] + (v * b[((k * n) + j)]));
            }
        }
    }
    let total = 0.0;
    for (let i = 0; i < (n * n); ++i) {
        total = (total + (c[i] * Number((1 + (i % 17)))));
    }
    return total;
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
