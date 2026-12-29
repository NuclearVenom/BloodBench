"use strict";

function kernel(seed) {
    let pixels = new Float64Array((256 * 168));
    let zbuf = new Float64Array((256 * 168));
    for (let j = 0; j < 480; ++j) {
        for (let i = 0; i < 640; ++i) {
            let x = (Number((i - 320)) * 0.014);
            let z = (2.0 + (Number(j) * 0.012));
            let u = ((x + 1.1) + (Number((seed % 5)) * 0.1));
            let v = (x - 1.3);
            let h = ((1.9 / ((1.0 + (u * u)) + ((z - 5.5) * (z - 5.5)))) + (1.4 / ((1.0 + (v * v)) + ((z - 4.2) * (z - 4.2)))));
            let xx = (128 + Math.trunc(((160.0 * x) / z)));
            let yy = (62 + Math.trunc(((160.0 * (1.3 - h)) / z)));
            if ((xx >= 0) && (xx < 256) && (yy >= 0) && (yy < 168)) {
                let off = ((yy * 256) + xx);
                if ((zbuf[off] == 0.0) || (z < zbuf[off])) {
                    zbuf[off] = z;
                    pixels[off] = Math.trunc(((100.0 + (78.0 * h)) - (9.0 * z)));
                }
            }
        }
    }
    let s = 0;
    for (let p = 0; p < (256 * 168); ++p) {
        s = (s + (pixels[p] * ((p % 127) + 1)));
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
