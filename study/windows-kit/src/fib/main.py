import sys, time, math

def fib(n):
    if (n < 2):
        return n
    return (fib((n - 1)) + fib((n - 2)))

def kernel(seed):
    return float(fib((29 + (seed % 2))))

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
