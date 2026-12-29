"use strict";

function kernel(seed) {
    let x = new Float64Array((128 * 128));
    let w = new Float64Array(72);
    for (let i = 0; i < (128 * 128); ++i) {
        x[i] = (Number((((i * seed) + Math.trunc((i / 127))) % 251)) / 256.0);
    }
    for (let k = 0; k < 72; ++k) {
        w[k] = (Number(((((k * 31) + seed) % 17) - 8)) / 16.0);
    }
    let total = 0.0;
    for (let c = 0; c < 8; ++c) {
        let channel = 0.0;
        for (let i = 0; i < 126; ++i) {
            for (let j = 0; j < 126; ++j) {
                let z = 0.01;
                for (let u = 0; u < 3; ++u) {
                    for (let v = 0; v < 3; ++v) {
                        z = (z + (x[((((i + u) * 128) + j) + v)] * w[(((c * 9) + (u * 3)) + v)]));
                    }
                }
                if (z > 0.0) {
                    channel = (channel + z);
                }
            }
        }
        total = (total + (channel * Number((c + 1))));
    }
    return total;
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
