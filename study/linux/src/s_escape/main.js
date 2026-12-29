"use strict";

function part(seed, shard) {
    let s = 0;
    for (let j = (shard * 50); j < ((shard * 50) + 50); ++j) {
        for (let i = 0; i < 320; ++i) {
            let a = ((Number((i - 208)) / 102.0) + (Number(seed) * 0.0001));
            let b = (Number((j - 100)) / 102.0);
            let x = 0.0;
            let y = 0.0;
            let k = 0;
            while ((k < 80) && (((x * x) + (y * y)) < 4.0)) {
                let u = (((x * x) - (y * y)) + a);
                y = (((2.0 * x) * y) + b);
                x = u;
                k = (k + 1);
            }
            s = (s + k);
        }
    }
    return Number(s);
}

function kernel(seed) {
    return (((part(seed, 0) + part(seed, 1)) + part(seed, 2)) + part(seed, 3));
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
