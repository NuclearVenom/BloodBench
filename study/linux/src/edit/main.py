import sys, time, math

def kernel(seed):
    n = 960
    row = [0] * ((n + 1))
    for k in range(0, (n + 1)):
        row[k] = k
    for i in range(1, (n + 1)):
        last = (i - 1)
        row[0] = i
        x = (((i * i) + (seed * i)) % 23)
        for j in range(1, (n + 1)):
            old = row[j]
            cost = last
            if (x != (((j * 73) + (j * j)) % 23)):
                cost = (cost + 1)
            if ((row[(j - 1)] + 1) < cost):
                cost = (row[(j - 1)] + 1)
            if ((old + 1) < cost):
                cost = (old + 1)
            row[j] = cost
            last = old
    return float(row[n])

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
