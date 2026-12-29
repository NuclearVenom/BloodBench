"use strict";

function part(seed, shard) {
    let state = (seed + (shard * 1009));
    let total = 0;
    for (let i = 0; i < 5000; ++i) {
        let pos = 0;
        for (let j = 0; j < 120; ++j) {
            state = ((state * 48271) % 2147483647);
            if ((state % 2) == 1) {
                pos = (pos + 1);
            }
            else {
                pos = (pos - 1);
            }
        }
        total = (total + (pos * pos));
    }
    return Number(total);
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
