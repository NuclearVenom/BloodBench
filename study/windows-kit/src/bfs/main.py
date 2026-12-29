import sys, time, math

def kernel(seed):
    n = 150000
    dist = [0] * (n)
    q = [0] * (n)
    q[0] = seed
    dist[seed] = 1
    head = 0
    count = 1
    total = 0
    while (head < count):
        u = q[head]
        head = (head + 1)
        total = (total + (dist[u] * (u + 1)))
        for k in range(0, 5):
            v = ((((u * (1 + (k * 12))) + 1) + (k * 7919)) % n)
            if (dist[v] == 0):
                dist[v] = (dist[u] + 1)
                q[count] = v
                count = (count + 1)
    return float(total)

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
