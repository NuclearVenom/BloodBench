"use strict";

function kernel(seed) {
    let n = 150000;
    let dist = new Float64Array(n);
    let q = new Float64Array(n);
    q[0] = seed;
    dist[seed] = 1;
    let head = 0;
    let count = 1;
    let total = 0;
    while (head < count) {
        let u = q[head];
        head = (head + 1);
        total = (total + (dist[u] * (u + 1)));
        for (let k = 0; k < 5; ++k) {
            let v = ((((u * (1 + (k * 12))) + 1) + (k * 7919)) % n);
            if (dist[v] == 0) {
                dist[v] = (dist[u] + 1);
                q[count] = v;
                count = (count + 1);
            }
        }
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
