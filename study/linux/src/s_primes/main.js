"use strict";

function part(seed, shard) {
    let lo = ((9000000 + (shard * 8000)) + (seed * 997));
    let s = 0;
    for (let i = lo; i < (lo + 8000); ++i) {
        if ((i % 2) == 1) {
            let d = 3;
            while (((d * d) <= i) && ((i % d) != 0)) {
                d = (d + 2);
            }
            if ((d * d) > i) {
                s = (s + i);
            }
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
