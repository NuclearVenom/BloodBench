"use strict";

function kernel(seed) {
    let n = 192;
    let a = new Float64Array((n * n));
    let b = new Float64Array(n);
    for (let i = 0; i < n; ++i) {
        b[i] = Number((i + seed));
        for (let j = 0; j < n; ++j) {
            a[((i * n) + j)] = (Number((((((i * 37) + (j * 23)) + seed) % 29) - 14)) / 32.0);
        }
        a[((i * n) + i)] = (a[((i * n) + i)] + 120.0);
    }
    for (let k = 0; k < n; ++k) {
        for (let i = (k + 1); i < n; ++i) {
            let q = (a[((i * n) + k)] / a[((k * n) + k)]);
            a[((i * n) + k)] = q;
            b[i] = (b[i] - (q * b[k]));
            for (let j = (k + 1); j < n; ++j) {
                a[((i * n) + j)] = (a[((i * n) + j)] - (q * a[((k * n) + j)]));
            }
        }
    }
    let s = 0.0;
    for (let t = 0; t < n; ++t) {
        let i = ((n - t) - 1);
        for (let j = (i + 1); j < n; ++j) {
            b[i] = (b[i] - (a[((i * n) + j)] * b[j]));
        }
        b[i] = (b[i] / a[((i * n) + i)]);
        s = (s + (b[i] * Number((i + 1))));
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
