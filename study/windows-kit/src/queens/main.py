import sys, time, math

def search(cols, left, right, allow):
    if (cols == 2047):
        return 1
    slots = ((2047 ^ ((cols | left) | right)) & allow)
    total = 0
    while (slots > 0):
        bit = (slots & (-slots))
        slots = (slots - bit)
        total = (total + search((cols | bit), (((left | bit) << 1) & 2047), ((right | bit) >> 1), 2047))
    return total

def kernel(seed):
    return float(search(0, 0, 0, (2047 ^ (1 << (seed % 11)))))

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
