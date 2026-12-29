#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
extern int64_t screen_ui(int64_t,int64_t,int64_t,int64_t,int64_t,int64_t);
#define ui screen_ui

double kernel(int64_t seed) {
    ui(0, 0, 0, 0, 0, 0);
    int64_t *a = calloc(240, sizeof(int64_t));
    for (int64_t frame = 0; frame < 100; ++frame) {
        int64_t pos = ui(3, (((frame * 37) + (seed * 7)) % 240), 0, 0, 0, 0);
        int64_t px = (28 + (22 * (pos % 20)));
        int64_t py = (36 + (22 * (pos / 20)));
        ui(1, 0, 0, 480, 320, 1186348);
        for (int64_t i = 0; i < 240; ++i) {
            int64_t x = (20 + (22 * (i % 20)));
            int64_t y = (28 + (22 * (i / 20)));
            if ((x <= px) && (px < (x + 19)) && (y <= py) && (py < (y + 19))) {
                a[i] = (1 - a[i]);
            }
            int64_t c = 2376531;
            if (a[i] == 1) {
                c = 5684154;
            }
            ui(1, x, y, 19, 19, c);
        }
        if ((frame + 1) < 100) {
            ui(2, 0, 0, 0, 0, 0);
        }
    }
    double result_value = (double)(ui(4, 0, 0, 0, 0, 0));
    free(a);
    return result_value;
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
