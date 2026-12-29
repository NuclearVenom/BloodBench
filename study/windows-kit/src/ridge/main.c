#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    double *x = calloc(16384, sizeof(double));
    double *y = calloc(1024, sizeof(double));
    double *w = calloc(16, sizeof(double));
    double *g = calloc(16, sizeof(double));
    for (int64_t i = 0; i < 1024; ++i) {
        for (int64_t j = 0; j < 16; ++j) {
            x[((i * 16) + j)] = ((double)(((((i * (17 + (j * seed))) + j) % 211) - 105)) / 128.0);
        }
        y[i] = (((1.3 * x[(i * 16)]) - (0.7 * x[((i * 16) + 3)])) + x[((i * 16) + 7)]);
    }
    double loss = 0.0;
    for (int64_t t = 0; t < 48; ++t) {
        loss = 0.0;
        for (int64_t j = 0; j < 16; ++j) {
            g[j] = 0.0;
        }
        for (int64_t i = 0; i < 1024; ++i) {
            double e = (-y[i]);
            for (int64_t j = 0; j < 16; ++j) {
                e = (e + (x[((i * 16) + j)] * w[j]));
            }
            loss = (loss + (e * e));
            for (int64_t j = 0; j < 16; ++j) {
                g[j] = (g[j] + (x[((i * 16) + j)] * e));
            }
        }
        for (int64_t j = 0; j < 16; ++j) {
            w[j] = (w[j] - (0.7 * ((g[j] / 1024.0) + (0.006 * w[j]))));
        }
    }
    double result_value = (loss + w[3]);
    free(x);
    free(y);
    free(w);
    free(g);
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
