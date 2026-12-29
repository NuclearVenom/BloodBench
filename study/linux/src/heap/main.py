import sys, time, math

def kernel(seed):
    n = 45000
    a = [0] * (n)
    x = seed
    for i in range(0, n):
        x = ((48271 * x) % 2147483647)
        a[i] = (x % 1000003)
    for t in range(0, (((n // 2) + n) - 1)):
        top = (((n // 2) - 1) - t)
        size = n
        if (top < 0):
            size = (n + top)
            top = 0
            tmp = a[0]
            a[0] = a[size]
            a[size] = tmp
        while (((top * 2) + 1) < size):
            c = ((top * 2) + 1)
            if (((c + 1) < size) and (a[(c + 1)] > a[c])):
                c = (c + 1)
            if (a[top] >= a[c]):
                break
            v = a[top]
            a[top] = a[c]
            a[c] = v
            top = c
    s = 0
    for j in range(0, n):
        s = (s + (a[j] * (1 + (j % 31))))
    return float(s)

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
