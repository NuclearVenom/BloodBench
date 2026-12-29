import sys, time, math
from concurrent.futures import ThreadPoolExecutor

def kernel(seed, shard):
    lo = ((9000000 + (shard * 8000)) + (seed * 997))
    s = 0
    for i in range(lo, (lo + 8000)):
        if ((i % 2) == 1):
            d = 3
            while (((d * d) <= i) and ((i % d) != 0)):
                d = (d + 2)
            if ((d * d) > i):
                s = (s + i)
    return float(s)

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
