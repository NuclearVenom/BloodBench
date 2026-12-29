import sys, time, math

def kernel(seed):
    x = [0.0] * (24576)
    y = [0.0] * (2048)
    w = [0.0] * (12)
    for i in range(0, 2048):
        for j in range(0, 12):
            x[((i * 12) + j)] = (float(((((i * ((j * seed) + 13)) + (j * 5)) % 223) - 111)) / 128.0)
        y[i] = 1.0
        if ((x[(i * 12)] + (0.4 * x[((i * 12) + 2)])) < x[((i * 12) + 3)]):
            y[i] = (-1.0)
    loss = 0.0
    for epoch in range(0, 20):
        loss = 0.0
        for i in range(0, 2048):
            dot = 0.0
            for j in range(0, 12):
                dot = (dot + (w[j] * x[((i * 12) + j)]))
            scale = 0.0
            if ((y[i] * dot) < 1.0):
                loss = ((loss + 1.0) - (y[i] * dot))
                scale = (0.015 * y[i])
            for j in range(0, 12):
                w[j] = ((w[j] * 0.99997) + (scale * x[((i * 12) + j)]))
    return (loss + w[0])

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
