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
    int64_t sel = 0;
    for (int64_t frame = 0; frame < 120; ++frame) {
        int64_t ev = ui(3, ((frame * seed) % 48), 0, 0, 0, 0);
        sel = (((sel + ev) + 1) % 48);
        ui(1, 0, 0, 480, 320, 1186348);
        ui(1, 22, 18, 132, 12, 14081776);
        ui(1, 22, 42, 423, 2, 3753315);
        for (int64_t i = 0; i < 48; ++i) {
            int64_t h = (24 + (((((i * 17) + frame) + seed) % 37) * 5));
            int64_t color = 3771057;
            if (i == sel) {
                color = 16343893;
            }
            ui(1, (24 + (i * 9)), (274 - h), 7, h, color);
        }
        if ((frame + 1) < 120) {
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
