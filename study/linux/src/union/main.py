import sys, time, math

def kernel(seed):
    n = 60000
    parent = [0] * (n)
    size = [0] * (n)
    for i in range(0, n):
        parent[i] = i
        size[i] = 1
    x = seed
    s = 0
    for t in range(0, 200000):
        x = ((x * 48271) % 2147483647)
        u = (x % n)
        x = ((x * 48271) % 2147483647)
        v = (x % n)
        while (u != parent[u]):
            parent[u] = parent[parent[u]]
            u = parent[u]
        while (v != parent[v]):
            parent[v] = parent[parent[v]]
            v = parent[v]
        if (u != v):
            if (size[u] < size[v]):
                tmp = u
                u = v
                v = tmp
            parent[v] = u
            size[u] = (size[u] + size[v])
        s = (s + size[u])
    return float(s)

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
