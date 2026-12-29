import sys, time, math

def part(seed, shard):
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
