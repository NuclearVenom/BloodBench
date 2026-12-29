#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    double *w = calloc(1024, sizeof(double));
    double *h = calloc(32, sizeof(double));
    double *nxt = calloc(32, sizeof(double));
    for (int64_t i = 0; i < 1024; ++i) {
        w[i] = ((double)(((((i * 13) + seed) % 31) - 15)) / 96.0);
    }
    double total = 0.0;
    for (int64_t t = 0; t < 1200; ++t) {
        double x = ((double)((((t * seed) % 79) - 39)) / 40.0);
        for (int64_t i = 0; i < 32; ++i) {
            double z = ((x * (double)((i + 1))) * 0.03125);
            for (int64_t j = 0; j < 32; ++j) {
                z = (z + (w[((i * 32) + j)] * h[j]));
            }
            double mag = z;
            if (z < 0.0) {
                mag = (-z);
            }
            nxt[i] = (z / (1.0 + mag));
        }
        for (int64_t j = 0; j < 32; ++j) {
            h[j] = nxt[j];
            total = (total + (h[j] * h[j]));
        }
    }
    double result_value = total;
    free(w);
    free(h);
    free(nxt);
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
