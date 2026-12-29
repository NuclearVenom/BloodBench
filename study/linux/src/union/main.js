"use strict";

function kernel(seed) {
    let n = 60000;
    let parent = new Float64Array(n);
    let size = new Float64Array(n);
    for (let i = 0; i < n; ++i) {
        parent[i] = i;
        size[i] = 1;
    }
    let x = seed;
    let s = 0;
    for (let t = 0; t < 200000; ++t) {
        x = ((x * 48271) % 2147483647);
        let u = (x % n);
        x = ((x * 48271) % 2147483647);
        let v = (x % n);
        while (u != parent[u]) {
            parent[u] = parent[parent[u]];
            u = parent[u];
        }
        while (v != parent[v]) {
            parent[v] = parent[parent[v]];
            v = parent[v];
        }
        if (u != v) {
            if (size[u] < size[v]) {
                let tmp = u;
                u = v;
                v = tmp;
            }
            parent[v] = u;
            size[u] = (size[u] + size[v]);
        }
        s = (s + size[u]);
    }
    return Number(s);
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
