import sys, time, math
import ctypes, os
ui=ctypes.CDLL(os.path.abspath("screen.dll")).screen_ui
ui.argtypes=[ctypes.c_int64]*6
ui.restype=ctypes.c_int64

def kernel(seed):
    ui(0, 0, 0, 0, 0, 0)
    sel = 0
    for frame in range(0, 120):
        ev = ui(3, ((frame * seed) % 48), 0, 0, 0, 0)
        sel = (((sel + ev) + 1) % 48)
        ui(1, 0, 0, 480, 320, 1186348)
        ui(1, 22, 18, 132, 12, 14081776)
        ui(1, 22, 42, 423, 2, 3753315)
        for i in range(0, 48):
            h = (24 + (((((i * 17) + frame) + seed) % 37) * 5))
            color = 3771057
            if (i == sel):
                color = 16343893
            ui(1, (24 + (i * 9)), (274 - h), 7, h, color)
        if ((frame + 1) < 120):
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
