#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    double *x = calloc(24576, sizeof(double));
    double *y = calloc(2048, sizeof(double));
    double *w = calloc(12, sizeof(double));
    for (int64_t i = 0; i < 2048; ++i) {
        for (int64_t j = 0; j < 12; ++j) {
            x[((i * 12) + j)] = ((double)(((((i * ((j * seed) + 13)) + (j * 5)) % 223) - 111)) / 128.0);
        }
        y[i] = 1.0;
        if ((x[(i * 12)] + (0.4 * x[((i * 12) + 2)])) < x[((i * 12) + 3)]) {
            y[i] = (-1.0);
        }
    }
    double loss = 0.0;
    for (int64_t epoch = 0; epoch < 20; ++epoch) {
        loss = 0.0;
        for (int64_t i = 0; i < 2048; ++i) {
            double dot = 0.0;
            for (int64_t j = 0; j < 12; ++j) {
                dot = (dot + (w[j] * x[((i * 12) + j)]));
            }
            double scale = 0.0;
            if ((y[i] * dot) < 1.0) {
                loss = ((loss + 1.0) - (y[i] * dot));
                scale = (0.015 * y[i]);
            }
            for (int64_t j = 0; j < 12; ++j) {
                w[j] = ((w[j] * 0.99997) + (scale * x[((i * 12) + j)]));
            }
        }
    }
    double result_value = (loss + w[0]);
    free(x);
    free(y);
    free(w);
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
