import sys, time, math

def kernel(seed):
    a = [0.0] * (8)
    b = [0.0] * (8)
    c = [0.0] * (8)
    w = [0.0] * (8)
    h = [0.0] * (8)
    g = [0.0] * (8)
    bias = 0.0
    for j in range(0, 8):
        a[j] = (float((((seed + (j * 17)) % 37) - 18)) / 32.0)
        b[j] = (float((((seed + (j * 13)) % 29) - 14)) / 32.0)
        c[j] = (float((((seed + (j * 3)) % 17) - 8)) / 32.0)
        w[j] = (float((((seed + (j * 11)) % 23) - 11)) / 32.0)
    loss = 0.0
    for epoch in range(0, 4000):
        loss = 0.0
        for i in range(0, 4):
            x = float((i % 2))
            y = float((i // 2))
            target = ((x + y) - ((2.0 * x) * y))
            pred = bias
            for j in range(0, 8):
                z = (((a[j] * x) + (b[j] * y)) + c[j])
                mag = z
                if (z < 0.0):
                    mag = (-z)
                g[j] = (1.0 / (1.0 + mag))
                h[j] = (z * g[j])
                pred = (pred + (w[j] * h[j]))
            err = (pred - target)
            loss = (loss + (err * err))
            for j in range(0, 8):
                delta = ((((0.045 * err) * w[j]) * g[j]) * g[j])
                a[j] = (a[j] - (delta * x))
                b[j] = (b[j] - (delta * y))
                c[j] = (c[j] - delta)
                w[j] = (w[j] - ((0.045 * err) * h[j]))
            bias = (bias - (0.045 * err))
    return (((loss * 100000.0) + w[0]) + a[3])

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
