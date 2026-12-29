import sys, time, math

def kernel(seed):
    n = 128
    a = [0.0] * ((n * n))
    b = [0.0] * ((n * n))
    c = [0.0] * ((n * n))
    for i in range(0, (n * n)):
        a[i] = (float(((((i * 7) + seed) % 53) - 26)) / 32.0)
        b[i] = (float(((((i * 11) + seed) % 37) - 18)) / 32.0)
    for i in range(0, n):
        for k in range(0, n):
            v = a[((i * n) + k)]
            for j in range(0, n):
                c[((i * n) + j)] = (c[((i * n) + j)] + (v * b[((k * n) + j)]))
    total = 0.0
    for i in range(0, (n * n)):
        total = (total + (c[i] * float((1 + (i % 17)))))
    return total

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
