"use strict";

function kernel(seed) {
    let n = 960;
    let row = new Float64Array((n + 1));
    for (let k = 0; k < (n + 1); ++k) {
        row[k] = k;
    }
    for (let i = 1; i < (n + 1); ++i) {
        let last = (i - 1);
        row[0] = i;
        let x = (((i * i) + (seed * i)) % 23);
        for (let j = 1; j < (n + 1); ++j) {
            let old = row[j];
            let cost = last;
            if (x != (((j * 73) + (j * j)) % 23)) {
                cost = (cost + 1);
            }
            if ((row[(j - 1)] + 1) < cost) {
                cost = (row[(j - 1)] + 1);
            }
            if ((old + 1) < cost) {
                cost = (old + 1);
            }
            row[j] = cost;
            last = old;
        }
    }
    return Number(row[n]);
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
