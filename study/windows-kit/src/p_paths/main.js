"use strict";
const {Worker, isMainThread, parentPort, workerData}=require('node:worker_threads');

function kernel(seed, shard) {
    let state = (seed + (shard * 1009));
    let total = 0;
    for (let i = 0; i < 5000; ++i) {
        let pos = 0;
        for (let j = 0; j < 120; ++j) {
            state = ((state * 48271) % 2147483647);
            if ((state % 2) == 1) {
                pos = (pos + 1);
            }
            else {
                pos = (pos - 1);
            }
        }
        total = (total + (pos * pos));
    }
    return Number(total);
}

function shard(seed,k) {
    return new Promise((ok,fail)=>{
        const worker=new Worker(__filename,{workerData:[seed,k]});
        let n;
        worker.on("message",value=>n=value);
        worker.on("error",fail);
        worker.on("exit",status=>status?fail(status):ok(n));
    });
}
async function run(seed){
    return (await Promise.all([0,1,2,3].map(k=>shard(seed,k)))).reduce((a,b)=>a+b,0);
}
if(!isMainThread)parentPort.postMessage(kernel(...workerData));
else (async()=>{
    const base=Number(process.argv[2]), rounds=Number(process.argv[3]);
    for(let trial=0;trial<rounds;trial++){
        const seed=base+trial;
        const t=process.hrtime.bigint();
        const answer=await run(seed);
        const elapsed=process.hrtime.bigint()-t;
        console.log(seed,answer,Number(elapsed));
    }
})();
