"use strict";

function search(cols, left, right, allow) {
    if (cols == 2047) {
        return 1;
    }
    let slots = ((2047 ^ ((cols | left) | right)) & allow);
    let total = 0;
    while (slots > 0) {
        let bit = (slots & (-slots));
        slots = (slots - bit);
        total = (total + search((cols | bit), (((left | bit) << 1) & 2047), ((right | bit) >> 1), 2047));
    }
    return total;
}

function kernel(seed) {
    return Number(search(0, 0, 0, (2047 ^ (1 << (seed % 11)))));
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
