import sys, time, math

def part(seed, shard):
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

def kernel(seed):
    return (((part(seed, 0) + part(seed, 1)) + part(seed, 2)) + part(seed, 3))

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
