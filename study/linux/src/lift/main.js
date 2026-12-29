"use strict";

class State {
    constructor(x,y,z){this.x=x;this.y=y;this.z=z;}
    step(request) {
        if (this.z > 0) {
            this.z = (this.z - 1);
        }
        else {
            if (this.x == this.y) {
                this.y = request;
                this.z = 3;
            }
            else {
                if (this.x < this.y) {
                    this.x = (this.x + 1);
                }
                else {
                    this.x = (this.x - 1);
                }
            }
        }
        return ((this.x * 7) + this.z);
    }
}

function kernel(seed) {
    let a = new State(0, 0, 0);
    let b = new State(32, 32, 0);
    let s = 0;
    for (let i = 0; i < 700000; ++i) {
        s = ((s + a.step(((i * seed) % 37))) + b.step(((i + seed) % 37)));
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
