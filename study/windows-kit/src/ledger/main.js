"use strict";

class State {
    constructor(x,y,z){this.x=x;this.y=y;this.z=z;}
    step(amount) {
        if ((this.x + amount) >= 0) {
            this.x = (this.x + amount);
            this.y = (this.y + 1);
            return amount;
        }
        this.z = (this.z + 1);
        return 0;
    }
}

function kernel(seed) {
    let a = new State(1000, 0, 0);
    let b = new State(1000, 0, 0);
    let s = 0;
    for (let i = 0; i < 450000; ++i) {
        let paid = a.step((-((i * seed) % 97)));
        b.step((-paid));
        let back = b.step((-((i + seed) % 89)));
        a.step((-back));
        s = ((s + a.x) + (3 * b.x));
    }
    return Number(((((s + (a.z * 7)) + b.z) + a.y) + b.y));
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
