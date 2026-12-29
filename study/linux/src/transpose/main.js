"use strict";

function kernel(seed) {
    let n = 1024;
    let a = new Float64Array((n * n));
    let b = new Float64Array((n * n));
    for (let i = 0; i < (n * n); ++i) {
        a[i] = Number((((i * seed) + 3) % 257));
    }
    for (let tr = 0; tr < 32; ++tr) {
        for (let tc = 0; tc < 32; ++tc) {
            for (let i = (tr * 32); i < ((tr * 32) + 32); ++i) {
                for (let j = (tc * 32); j < ((tc * 32) + 32); ++j) {
                    b[((j * n) + i)] = a[((i * n) + j)];
                }
            }
        }
    }
    let total = 0.0;
    for (let i = 0; i < (n * n); ++i) {
        total = (total + (b[i] * Number(((i % 29) + 1))));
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
