"use strict";
const {Worker, isMainThread, parentPort, workerData}=require('node:worker_threads');

function kernel(seed, shard) {
    let s = 0;
    for (let j = (shard * 50); j < ((shard * 50) + 50); ++j) {
        for (let i = 0; i < 320; ++i) {
            let a = ((Number((i - 208)) / 102.0) + (Number(seed) * 0.0001));
            let b = (Number((j - 100)) / 102.0);
            let x = 0.0;
            let y = 0.0;
            let k = 0;
            while ((k < 80) && (((x * x) + (y * y)) < 4.0)) {
                let u = (((x * x) - (y * y)) + a);
                y = (((2.0 * x) * y) + b);
                x = u;
                k = (k + 1);
            }
            s = (s + k);
        }
    }
    return Number(s);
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
