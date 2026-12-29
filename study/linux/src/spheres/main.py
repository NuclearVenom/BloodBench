import sys, time, math

def kernel(seed):
    pixels = [0] * ((256 * 168))
    for j in range(0, 168):
        for i in range(0, 256):
            x = (float((i - 128)) / 165.0)
            y = (float((j - 84)) / 165.0)
            mag = (((x * x) + (y * y)) + 1.0)
            best = 1000.0
            color = (25 + (j // 4))
            for k in range(0, 6):
                a = ((float(((k % 3) - 1)) * 1.45) + (float((seed % 7)) * 0.018))
                b = (float(((2 * (k // 3)) - 1)) * 0.67)
                c = (3.9 + (0.13 * float(k)))
                dot = (((a * x) + (b * y)) + c)
                disc = ((dot * dot) - (mag * ((((a * a) + (b * b)) + (c * c)) - 0.41)))
                if (disc > 0.0):
                    t = ((dot - math.sqrt(disc)) / mag)
                    if (t < best):
                        best = t
                        light = ((((a - (t * x)) * 0.45) + ((b - (t * y)) * 0.7)) + ((c - t) * 0.45))
                        if (light < 0.0):
                            light = 0.0
                        color = (58 + int((300.0 * light)))
            pixels[((j * 256) + i)] = color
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
