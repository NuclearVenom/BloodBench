import sys, time, math
import ctypes, os
ui=ctypes.CDLL(os.path.abspath("screen.dll")).screen_ui
ui.argtypes=[ctypes.c_int64]*6
ui.restype=ctypes.c_int64

def kernel(seed):
    ui(0, 0, 0, 0, 0, 0)
    top = 0
    for frame in range(0, 150):
        delta = ui(3, ((frame + seed) % 19), 0, 0, 0, 0)
        top = ((top + delta) % 9990)
        ui(1, 0, 0, 480, 320, 1186348)
        for i in range(0, 10):
            y = (10 + (30 * i))
            row = (top + i)
            c = 2376531
            if (i == (frame % 10)):
                c = 4087140
            ui(1, 14, y, 444, 27, c)
            ui(1, 25, (y + 8), (50 + (row % 109)), 10, 13163243)
            ui(1, 218, (y + 10), 215, 6, 1186348)
            ui(1, 218, (y + 10), ((row * 53) % 215), 6, 5684154)
        ui(1, 465, (8 + ((top * 270) // 10000)), 5, 30, 16343893)
        if ((frame + 1) < 150):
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
