import sys, time, math

def kernel(seed):
    x = seed
    total = 0
    for i in range(0, 2000000):
        x = ((48271 * x) % 2147483647)
        total = (total + (x % 101))
    return float(total)

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
