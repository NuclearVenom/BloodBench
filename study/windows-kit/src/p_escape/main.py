import sys, time, math
from concurrent.futures import ThreadPoolExecutor

def kernel(seed, shard):
    s = 0
    for j in range((shard * 50), ((shard * 50) + 50)):
        for i in range(0, 320):
            a = ((float((i - 208)) / 102.0) + (float(seed) * 0.0001))
            b = (float((j - 100)) / 102.0)
            x = 0.0
            y = 0.0
            k = 0
            while ((k < 80) and (((x * x) + (y * y)) < 4.0)):
                u = (((x * x) - (y * y)) + a)
                y = (((2.0 * x) * y) + b)
                x = u
                k = (k + 1)
            s = (s + k)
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
