#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    double *a = calloc(8, sizeof(double));
    double *b = calloc(8, sizeof(double));
    double *c = calloc(8, sizeof(double));
    double *w = calloc(8, sizeof(double));
    double *h = calloc(8, sizeof(double));
    double *g = calloc(8, sizeof(double));
    double bias = 0.0;
    for (int64_t j = 0; j < 8; ++j) {
        a[j] = ((double)((((seed + (j * 17)) % 37) - 18)) / 32.0);
        b[j] = ((double)((((seed + (j * 13)) % 29) - 14)) / 32.0);
        c[j] = ((double)((((seed + (j * 3)) % 17) - 8)) / 32.0);
        w[j] = ((double)((((seed + (j * 11)) % 23) - 11)) / 32.0);
    }
    double loss = 0.0;
    for (int64_t epoch = 0; epoch < 4000; ++epoch) {
        loss = 0.0;
        for (int64_t i = 0; i < 4; ++i) {
            double x = (double)((i % 2));
            double y = (double)((i / 2));
            double target = ((x + y) - ((2.0 * x) * y));
            double pred = bias;
            for (int64_t j = 0; j < 8; ++j) {
                double z = (((a[j] * x) + (b[j] * y)) + c[j]);
                double mag = z;
                if (z < 0.0) {
                    mag = (-z);
                }
                g[j] = (1.0 / (1.0 + mag));
                h[j] = (z * g[j]);
                pred = (pred + (w[j] * h[j]));
            }
            double err = (pred - target);
            loss = (loss + (err * err));
            for (int64_t j = 0; j < 8; ++j) {
                double delta = ((((0.045 * err) * w[j]) * g[j]) * g[j]);
                a[j] = (a[j] - (delta * x));
                b[j] = (b[j] - (delta * y));
                c[j] = (c[j] - delta);
                w[j] = (w[j] - ((0.045 * err) * h[j]));
            }
            bias = (bias - (0.045 * err));
        }
    }
    double result_value = (((loss * 100000.0) + w[0]) + a[3]);
    free(a);
    free(b);
    free(c);
    free(w);
    free(h);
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
