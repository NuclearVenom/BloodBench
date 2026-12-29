import sys, time, math

def kernel(seed):
    pixels = [0] * ((192 * 128))
    for j in range(0, 128):
        for i in range(0, 192):
            dx = (float((i - 96)) / 128.0)
            dy = (float((j - 64)) / 128.0)
            depth = 1.0
            color = (15 + (j // 6))
            for k in range(0, 36):
                a = ((depth * dx) - (float((seed - 9)) * 0.012))
                b = (((depth * dy) * 0.8) + ((depth - 3.0) * 0.6))
                c = (((depth * dy) * 0.6) - ((depth - 3.0) * 0.8))
                q = (math.sqrt(((a * a) + (b * b))) - 0.86)
                dist = (math.sqrt(((q * q) + (c * c))) - 0.27)
                if (dist < 0.001):
                    color = (245 - (5 * k))
                    break
                depth = (depth + (dist * 0.75))
                if (depth > 5.0):
                    break
            pixels[((j * 192) + i)] = color
    s = 0
    for p in range(0, (192 * 128)):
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
