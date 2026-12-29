"use strict";

class State {
    constructor(x,y,z){this.x=x;this.y=y;this.z=z;}
    step(qty) {
        this.x = (this.x + this.y);
        if (this.x > this.z) {
            this.x = this.z;
        }
        if (qty > this.x) {
            return 0;
        }
        this.x = (this.x - qty);
        return qty;
    }
}

function kernel(seed) {
    let first = new State(0, 13, 120);
    let second = new State(0, 11, 79);
    let s = 0;
    for (let i = 0; i < 800000; ++i) {
        let v = first.step(((i * seed) % 41));
        s = ((s + second.step(v)) + second.x);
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
