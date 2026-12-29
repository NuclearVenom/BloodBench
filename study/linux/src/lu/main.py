import sys, time, math

def kernel(seed):
    n = 192
    a = [0.0] * ((n * n))
    b = [0.0] * (n)
    for i in range(0, n):
        b[i] = float((i + seed))
        for j in range(0, n):
            a[((i * n) + j)] = (float((((((i * 37) + (j * 23)) + seed) % 29) - 14)) / 32.0)
        a[((i * n) + i)] = (a[((i * n) + i)] + 120.0)
    for k in range(0, n):
        for i in range((k + 1), n):
            q = (a[((i * n) + k)] / a[((k * n) + k)])
            a[((i * n) + k)] = q
            b[i] = (b[i] - (q * b[k]))
            for j in range((k + 1), n):
                a[((i * n) + j)] = (a[((i * n) + j)] - (q * a[((k * n) + j)]))
    s = 0.0
    for t in range(0, n):
        i = ((n - t) - 1)
        for j in range((i + 1), n):
            b[i] = (b[i] - (a[((i * n) + j)] * b[j]))
        b[i] = (b[i] / a[((i * n) + i)])
        s = (s + (b[i] * float((i + 1))))
    return s

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
