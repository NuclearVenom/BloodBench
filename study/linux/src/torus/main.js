"use strict";

function kernel(seed) {
    let pixels = new Float64Array((192 * 128));
    for (let j = 0; j < 128; ++j) {
        for (let i = 0; i < 192; ++i) {
            let dx = (Number((i - 96)) / 128.0);
            let dy = (Number((j - 64)) / 128.0);
            let depth = 1.0;
            let color = (15 + Math.trunc((j / 6)));
            for (let k = 0; k < 36; ++k) {
                let a = ((depth * dx) - (Number((seed - 9)) * 0.012));
                let b = (((depth * dy) * 0.8) + ((depth - 3.0) * 0.6));
                let c = (((depth * dy) * 0.6) - ((depth - 3.0) * 0.8));
                let q = (Math.sqrt(((a * a) + (b * b))) - 0.86);
                let dist = (Math.sqrt(((q * q) + (c * c))) - 0.27);
                if (dist < 0.001) {
                    color = (245 - (5 * k));
                    break;
                }
                depth = (depth + (dist * 0.75));
                if (depth > 5.0) {
                    break;
                }
            }
            pixels[((j * 192) + i)] = color;
        }
    }
    let s = 0;
    for (let p = 0; p < (192 * 128); ++p) {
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
