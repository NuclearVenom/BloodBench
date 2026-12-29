import sys, time, math
from concurrent.futures import ThreadPoolExecutor

def kernel(seed, shard):
    state = (seed + (shard * 1009))
    total = 0
    for i in range(0, 5000):
        pos = 0
        for j in range(0, 120):
            state = ((state * 48271) % 2147483647)
            if ((state % 2) == 1):
                pos = (pos + 1)
            else:
                pos = (pos - 1)
        total = (total + (pos * pos))
    return float(total)

def run(seed):
    with ThreadPoolExecutor(max_workers=4) as pool:
        return sum(pool.map(lambda k:kernel(seed,k),range(4)))
if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=run(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
