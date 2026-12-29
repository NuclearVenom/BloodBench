import sys, time, math

def kernel(seed):
    n = 1024
    a = [0.0] * ((n * n))
    b = [0.0] * ((n * n))
    for i in range(0, (n * n)):
        a[i] = float((((i * seed) + 3) % 257))
    for tr in range(0, 32):
        for tc in range(0, 32):
            for i in range((tr * 32), ((tr * 32) + 32)):
                for j in range((tc * 32), ((tc * 32) + 32)):
                    b[((j * n) + i)] = a[((i * n) + j)]
    total = 0.0
    for i in range(0, (n * n)):
        total = (total + (b[i] * float(((i % 29) + 1))))
    return total

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
