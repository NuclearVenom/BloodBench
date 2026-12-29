"use strict";
const {Worker, isMainThread, parentPort, workerData}=require('node:worker_threads');

function kernel(seed, shard) {
    let lo = ((9000000 + (shard * 8000)) + (seed * 997));
    let s = 0;
    for (let i = lo; i < (lo + 8000); ++i) {
        if ((i % 2) == 1) {
            let d = 3;
            while (((d * d) <= i) && ((i % d) != 0)) {
                d = (d + 2);
            }
            if ((d * d) > i) {
                s = (s + i);
            }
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
