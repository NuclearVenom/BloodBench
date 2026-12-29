import sys, time, math

def kernel(seed):
    pixels = [0] * ((256 * 168))
    zbuf = [0.0] * ((256 * 168))
    for j in range(0, 480):
        for i in range(0, 640):
            x = (float((i - 320)) * 0.014)
            z = (2.0 + (float(j) * 0.012))
            u = ((x + 1.1) + (float((seed % 5)) * 0.1))
            v = (x - 1.3)
            h = ((1.9 / ((1.0 + (u * u)) + ((z - 5.5) * (z - 5.5)))) + (1.4 / ((1.0 + (v * v)) + ((z - 4.2) * (z - 4.2)))))
            xx = (128 + int(((160.0 * x) / z)))
            yy = (62 + int(((160.0 * (1.3 - h)) / z)))
            if ((xx >= 0) and (xx < 256) and (yy >= 0) and (yy < 168)):
                off = ((yy * 256) + xx)
                if ((zbuf[off] == 0.0) or (z < zbuf[off])):
                    zbuf[off] = z
                    pixels[off] = int(((100.0 + (78.0 * h)) - (9.0 * z)))
    s = 0
    for p in range(0, (256 * 168)):
        s = (s + (pixels[p] * ((p % 127) + 1)))
    return float(s)

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
