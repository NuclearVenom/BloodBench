"use strict";

function kernel(seed) {
    let n = 45000;
    let a = new Float64Array(n);
    let x = seed;
    for (let i = 0; i < n; ++i) {
        x = ((48271 * x) % 2147483647);
        a[i] = (x % 1000003);
    }
    for (let t = 0; t < ((Math.trunc((n / 2)) + n) - 1); ++t) {
        let top = ((Math.trunc((n / 2)) - 1) - t);
        let size = n;
        if (top < 0) {
            size = (n + top);
            top = 0;
            let tmp = a[0];
            a[0] = a[size];
            a[size] = tmp;
        }
        while (((top * 2) + 1) < size) {
            let c = ((top * 2) + 1);
            if (((c + 1) < size) && (a[(c + 1)] > a[c])) {
                c = (c + 1);
            }
            if (a[top] >= a[c]) {
                break;
            }
            let v = a[top];
            a[top] = a[c];
            a[c] = v;
            top = c;
        }
    }
    let s = 0;
    for (let j = 0; j < n; ++j) {
        s = (s + (a[j] * (1 + (j % 31))));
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
