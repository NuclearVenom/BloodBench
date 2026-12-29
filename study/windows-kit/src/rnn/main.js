"use strict";

function kernel(seed) {
    let w = new Float64Array(1024);
    let h = new Float64Array(32);
    let nxt = new Float64Array(32);
    for (let i = 0; i < 1024; ++i) {
        w[i] = (Number(((((i * 13) + seed) % 31) - 15)) / 96.0);
    }
    let total = 0.0;
    for (let t = 0; t < 1200; ++t) {
        let x = (Number((((t * seed) % 79) - 39)) / 40.0);
        for (let i = 0; i < 32; ++i) {
            let z = ((x * Number((i + 1))) * 0.03125);
            for (let j = 0; j < 32; ++j) {
                z = (z + (w[((i * 32) + j)] * h[j]));
            }
            let mag = z;
            if (z < 0.0) {
                mag = (-z);
            }
            nxt[i] = (z / (1.0 + mag));
        }
        for (let j = 0; j < 32; ++j) {
            h[j] = nxt[j];
            total = (total + (h[j] * h[j]));
        }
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
