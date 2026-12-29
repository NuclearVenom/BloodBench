import sys, time, math

def kernel(seed):
    x = [0.0] * (16384)
    y = [0.0] * (1024)
    w = [0.0] * (16)
    g = [0.0] * (16)
    for i in range(0, 1024):
        for j in range(0, 16):
            x[((i * 16) + j)] = (float(((((i * (17 + (j * seed))) + j) % 211) - 105)) / 128.0)
        y[i] = (((1.3 * x[(i * 16)]) - (0.7 * x[((i * 16) + 3)])) + x[((i * 16) + 7)])
    loss = 0.0
    for t in range(0, 48):
        loss = 0.0
        for j in range(0, 16):
            g[j] = 0.0
        for i in range(0, 1024):
            e = (-y[i])
            for j in range(0, 16):
                e = (e + (x[((i * 16) + j)] * w[j]))
            loss = (loss + (e * e))
            for j in range(0, 16):
                g[j] = (g[j] + (x[((i * 16) + j)] * e))
        for j in range(0, 16):
            w[j] = (w[j] - (0.7 * ((g[j] / 1024.0) + (0.006 * w[j]))))
    return (loss + w[3])

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
