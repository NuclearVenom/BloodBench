"use strict";

function kernel(seed) {
    let x = seed;
    let total = 0;
    for (let i = 0; i < 2000000; ++i) {
        x = ((48271 * x) % 2147483647);
        total = (total + (x % 101));
    }
    return Number(total);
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
