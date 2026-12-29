import sys, time, math

def kernel(seed):
    n = 96
    u = [0.0] * ((n * n))
    old = [0.0] * ((n * n))
    nxt = [0.0] * ((n * n))
    u[(((45 * n) + seed) + 32)] = 1.0
    u[((52 * n) + 52)] = 0.5
    for t in range(0, 100):
        for i in range(1, (n - 1)):
            for j in range(1, (n - 1)):
                p = ((i * n) + j)
                lap = ((((u[(p - 1)] + u[(p + 1)]) + u[(p - n)]) + u[(p + n)]) - (4.0 * u[p]))
                nxt[p] = (((1.996 * u[p]) - (0.996 * old[p])) + (0.21 * lap))
        for k in range(0, (n * n)):
            old[k] = u[k]
            u[k] = nxt[k]
    s = 0.0
    for i in range(0, (n * n)):
        s = (s + ((u[i] * u[i]) * float((1 + (i % 37)))))
    return s

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
