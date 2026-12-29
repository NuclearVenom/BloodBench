"use strict";

function fib(n) {
    if (n < 2) {
        return n;
    }
    return (fib((n - 1)) + fib((n - 2)));
}

function kernel(seed) {
    return Number(fib((29 + (seed % 2))));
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
