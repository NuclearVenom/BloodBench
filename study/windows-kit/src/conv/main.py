import sys, time, math

def kernel(seed):
    x = [0.0] * ((128 * 128))
    w = [0.0] * (72)
    for i in range(0, (128 * 128)):
        x[i] = (float((((i * seed) + (i // 127)) % 251)) / 256.0)
    for k in range(0, 72):
        w[k] = (float(((((k * 31) + seed) % 17) - 8)) / 16.0)
    total = 0.0
    for c in range(0, 8):
        channel = 0.0
        for i in range(0, 126):
            for j in range(0, 126):
                z = 0.01
                for u in range(0, 3):
                    for v in range(0, 3):
                        z = (z + (x[((((i + u) * 128) + j) + v)] * w[(((c * 9) + (u * 3)) + v)]))
                if (z > 0.0):
                    channel = (channel + z)
        total = (total + (channel * float((c + 1))))
    return total

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
