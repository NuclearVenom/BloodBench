#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <vector>
extern "C" int64_t screen_ui(int64_t,int64_t,int64_t,int64_t,int64_t,int64_t);
#define ui screen_ui

double kernel(int64_t seed) {
    ui(0, 0, 0, 0, 0, 0);
    int64_t top = 0;
    for (int64_t frame = 0; frame < 150; ++frame) {
        int64_t delta = ui(3, ((frame + seed) % 19), 0, 0, 0, 0);
        top = ((top + delta) % 9990);
        ui(1, 0, 0, 480, 320, 1186348);
        for (int64_t i = 0; i < 10; ++i) {
            int64_t y = (10 + (30 * i));
            int64_t row = (top + i);
            int64_t c = 2376531;
            if (i == (frame % 10)) {
                c = 4087140;
            }
            ui(1, 14, y, 444, 27, c);
            ui(1, 25, (y + 8), (50 + (row % 109)), 10, 13163243);
            ui(1, 218, (y + 10), 215, 6, 1186348);
            ui(1, 218, (y + 10), ((row * 53) % 215), 6, 5684154);
        }
        ui(1, 465, (8 + ((top * 270) / 10000)), 5, 30, 16343893);
        if ((frame + 1) < 150) {
            ui(2, 0, 0, 0, 0, 0);
        }
    }
    return (double)(ui(4, 0, 0, 0, 0, 0));
}

static int64_t now_ns(void) {
    LARGE_INTEGER q,f;
    QueryPerformanceFrequency(&f);
    QueryPerformanceCounter(&q);
    return (q.QuadPart/f.QuadPart)*1000000000LL+(q.QuadPart%f.QuadPart)*1000000000LL/f.QuadPart;
}
int main(int argc,char**argv){
    int64_t base=atoll(argv[1]), rounds=atoll(argv[2]);
    for(int64_t trial=0;trial<rounds;trial++){
        int64_t seed=base+trial;
        int64_t t=now_ns();
        double answer=kernel(seed);
        int64_t elapsed=now_ns()-t;
        printf("%lld %.17g %lld\n",(long long)seed,answer,(long long)elapsed);
    }
    return 0;
}
