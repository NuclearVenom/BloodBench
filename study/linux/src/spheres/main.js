"use strict";

function kernel(seed) {
    let pixels = new Float64Array((256 * 168));
    for (let j = 0; j < 168; ++j) {
        for (let i = 0; i < 256; ++i) {
            let x = (Number((i - 128)) / 165.0);
            let y = (Number((j - 84)) / 165.0);
            let mag = (((x * x) + (y * y)) + 1.0);
            let best = 1000.0;
            let color = (25 + Math.trunc((j / 4)));
            for (let k = 0; k < 6; ++k) {
                let a = ((Number(((k % 3) - 1)) * 1.45) + (Number((seed % 7)) * 0.018));
                let b = (Number(((2 * Math.trunc((k / 3))) - 1)) * 0.67);
                let c = (3.9 + (0.13 * Number(k)));
                let dot = (((a * x) + (b * y)) + c);
                let disc = ((dot * dot) - (mag * ((((a * a) + (b * b)) + (c * c)) - 0.41)));
                if (disc > 0.0) {
                    let t = ((dot - Math.sqrt(disc)) / mag);
                    if (t < best) {
                        best = t;
                        let light = ((((a - (t * x)) * 0.45) + ((b - (t * y)) * 0.7)) + ((c - t) * 0.45));
                        if (light < 0.0) {
                            light = 0.0;
                        }
                        color = (58 + Math.trunc((300.0 * light)));
                    }
                }
            }
            pixels[((j * 256) + i)] = color;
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
