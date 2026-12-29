import sys, time, math

def kernel(seed):
    w = [0.0] * (1024)
    h = [0.0] * (32)
    nxt = [0.0] * (32)
    for i in range(0, 1024):
        w[i] = (float(((((i * 13) + seed) % 31) - 15)) / 96.0)
    total = 0.0
    for t in range(0, 1200):
        x = (float((((t * seed) % 79) - 39)) / 40.0)
        for i in range(0, 32):
            z = ((x * float((i + 1))) * 0.03125)
            for j in range(0, 32):
                z = (z + (w[((i * 32) + j)] * h[j]))
            mag = z
            if (z < 0.0):
                mag = (-z)
            nxt[i] = (z / (1.0 + mag))
        for j in range(0, 32):
            h[j] = nxt[j]
            total = (total + (h[j] * h[j]))
    return total

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
