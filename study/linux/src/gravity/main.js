"use strict";

function kernel(seed) {
    let n = 96;
    let x = new Float64Array(n);
    let y = new Float64Array(n);
    let u = new Float64Array(n);
    let v = new Float64Array(n);
    for (let i = 0; i < n; ++i) {
        x[i] = (Number(((((i * 173) + seed) % 199) - 99)) / 100.0);
        y[i] = (Number(((((i * i) + (seed * i)) % 211) - 105)) / 100.0);
        u[i] = (0.1 * y[i]);
        v[i] = ((-0.1) * x[i]);
    }
    for (let t = 0; t < 72; ++t) {
        for (let i = 0; i < n; ++i) {
            let ax = 0.0;
            let ay = 0.0;
            for (let j = 0; j < n; ++j) {
                let dx = (x[j] - x[i]);
                let dy = (y[j] - y[i]);
                let r = (((dx * dx) + (dy * dy)) + 0.001);
                let fac = (1e-05 / (r * Math.sqrt(r)));
                ax = (ax + (fac * dx));
                ay = (ay + (fac * dy));
            }
            u[i] = (u[i] + ax);
            v[i] = (v[i] + ay);
        }
        for (let k = 0; k < n; ++k) {
            x[k] = (x[k] + (0.001 * u[k]));
            y[k] = (y[k] + (0.001 * v[k]));
        }
    }
    let s = 0.0;
    for (let i = 0; i < n; ++i) {
        s = (s + (((x[i] * x[i]) + (y[i] * y[i])) * Number((i + 1))));
    }
    return s;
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
