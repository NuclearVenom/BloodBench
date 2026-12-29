import sys, time, math
import ctypes, os
ui=ctypes.CDLL(os.path.abspath("screen.dll")).screen_ui
ui.argtypes=[ctypes.c_int64]*6
ui.restype=ctypes.c_int64

def kernel(seed):
    ui(0, 0, 0, 0, 0, 0)
    a = [0] * (240)
    for frame in range(0, 100):
        pos = ui(3, (((frame * 37) + (seed * 7)) % 240), 0, 0, 0, 0)
        px = (28 + (22 * (pos % 20)))
        py = (36 + (22 * (pos // 20)))
        ui(1, 0, 0, 480, 320, 1186348)
        for i in range(0, 240):
            x = (20 + (22 * (i % 20)))
            y = (28 + (22 * (i // 20)))
            if ((x <= px) and (px < (x + 19)) and (y <= py) and (py < (y + 19))):
                a[i] = (1 - a[i])
            c = 2376531
            if (a[i] == 1):
                c = 5684154
            ui(1, x, y, 19, 19, c)
        if ((frame + 1) < 100):
            ui(2, 0, 0, 0, 0, 0)
    return float(ui(4, 0, 0, 0, 0, 0))

if __name__=="__main__":
    base,rounds=map(int,sys.argv[1:3])
    for trial in range(rounds):
        seed=base+trial
        t=time.perf_counter_ns()
        answer=kernel(seed)
        elapsed=time.perf_counter_ns()-t
        print(seed,answer,elapsed)
