import sys, time, math

def kernel(seed):
    n = 96
    x = [0.0] * (n)
    y = [0.0] * (n)
    u = [0.0] * (n)
    v = [0.0] * (n)
    for i in range(0, n):
        x[i] = (float(((((i * 173) + seed) % 199) - 99)) / 100.0)
        y[i] = (float(((((i * i) + (seed * i)) % 211) - 105)) / 100.0)
        u[i] = (0.1 * y[i])
        v[i] = ((-0.1) * x[i])
    for t in range(0, 72):
        for i in range(0, n):
            ax = 0.0
            ay = 0.0
            for j in range(0, n):
                dx = (x[j] - x[i])
                dy = (y[j] - y[i])
                r = (((dx * dx) + (dy * dy)) + 0.001)
                fac = (1e-05 / (r * math.sqrt(r)))
                ax = (ax + (fac * dx))
                ay = (ay + (fac * dy))
            u[i] = (u[i] + ax)
            v[i] = (v[i] + ay)
        for k in range(0, n):
            x[k] = (x[k] + (0.001 * u[k]))
            y[k] = (y[k] + (0.001 * v[k]))
    s = 0.0
    for i in range(0, n):
        s = (s + (((x[i] * x[i]) + (y[i] * y[i])) * float((i + 1))))
    return s

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
