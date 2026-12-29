import sys, time, math

def kernel(seed):
    n = 80
    u = [0.0] * ((n * n))
    v = [0.0] * ((n * n))
    a = [0.0] * ((n * n))
    b = [0.0] * ((n * n))
    for i in range(0, (n * n)):
        u[i] = 1.0
        if (((i % n) > 30) and ((i % n) < 50) and ((i // n) > 30) and ((i // n) < 50)):
            u[i] = 0.5
            v[i] = (0.23 + (float(((i * seed) % 17)) * 0.002))
    for t in range(0, 80):
        for y in range(1, (n - 1)):
            for x in range(1, (n - 1)):
                j = ((y * n) + x)
                du = ((((u[(j - 1)] + u[(j + 1)]) + u[(j - n)]) + u[(j + n)]) - (4.0 * u[j]))
                dv = ((((v[(j - 1)] + v[(j + 1)]) + v[(j - n)]) + v[(j + n)]) - (4.0 * v[j]))
                z = ((u[j] * v[j]) * v[j])
                a[j] = (((u[j] + (0.16 * du)) - z) + (0.035 * (1.0 - u[j])))
                b[j] = (((v[j] + (0.08 * dv)) + z) - (0.097 * v[j]))
        for y in range(1, (n - 1)):
            for x in range(1, (n - 1)):
                j = ((y * n) + x)
                u[j] = a[j]
                v[j] = b[j]
    s = 0.0
    for i in range(0, (n * n)):
        s = (s + (v[i] * float((1 + (i % 43)))))
    return s

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
