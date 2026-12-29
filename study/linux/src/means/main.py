import sys, time, math

def kernel(seed):
    x = [0.0] * (4096)
    y = [0.0] * (4096)
    a = [0.0] * (8)
    b = [0.0] * (8)
    u = [0.0] * (8)
    v = [0.0] * (8)
    count = [0] * (8)
    state = seed
    for i in range(0, 4096):
        state = ((state * 48271) % 2147483647)
        x[i] = (float((state % 4096)) / 4096.0)
        state = ((state * 48271) % 2147483647)
        y[i] = (float((state % 4096)) / 4096.0)
    for j in range(0, 8):
        a[j] = x[j]
        b[j] = y[j]
    loss = 0.0
    for t in range(0, 24):
        loss = 0.0
        for j in range(0, 8):
            u[j] = 0.0
            v[j] = 0.0
            count[j] = 0
        for i in range(0, 4096):
            best = 9.0
            which = 0
            for j in range(0, 8):
                dx = (a[j] - x[i])
                dy = (b[j] - y[i])
                z = ((dx * dx) + (dy * dy))
                if (z < best):
                    best = z
                    which = j
            loss = (loss + best)
            u[which] = (u[which] + x[i])
            v[which] = (v[which] + y[i])
            count[which] = (count[which] + 1)
        for j in range(0, 8):
            if (count[j] > 0):
                a[j] = (u[j] / float(count[j]))
                b[j] = (v[j] / float(count[j]))
    return ((loss + a[0]) + b[1])

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
