#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    int64_t n = 80;
    double *u = calloc((n * n), sizeof(double));
    double *v = calloc((n * n), sizeof(double));
    double *a = calloc((n * n), sizeof(double));
    double *b = calloc((n * n), sizeof(double));
    for (int64_t i = 0; i < (n * n); ++i) {
        u[i] = 1.0;
        if (((i % n) > 30) && ((i % n) < 50) && ((i / n) > 30) && ((i / n) < 50)) {
            u[i] = 0.5;
            v[i] = (0.23 + ((double)(((i * seed) % 17)) * 0.002));
        }
    }
    for (int64_t t = 0; t < 80; ++t) {
        for (int64_t y = 1; y < (n - 1); ++y) {
            for (int64_t x = 1; x < (n - 1); ++x) {
                int64_t j = ((y * n) + x);
                double du = ((((u[(j - 1)] + u[(j + 1)]) + u[(j - n)]) + u[(j + n)]) - (4.0 * u[j]));
                double dv = ((((v[(j - 1)] + v[(j + 1)]) + v[(j - n)]) + v[(j + n)]) - (4.0 * v[j]));
                double z = ((u[j] * v[j]) * v[j]);
                a[j] = (((u[j] + (0.16 * du)) - z) + (0.035 * (1.0 - u[j])));
                b[j] = (((v[j] + (0.08 * dv)) + z) - (0.097 * v[j]));
            }
        }
        for (int64_t y = 1; y < (n - 1); ++y) {
            for (int64_t x = 1; x < (n - 1); ++x) {
                int64_t j = ((y * n) + x);
                u[j] = a[j];
                v[j] = b[j];
            }
        }
    }
    double s = 0.0;
    for (int64_t i = 0; i < (n * n); ++i) {
        s = (s + (v[i] * (double)((1 + (i % 43)))));
    }
    double result_value = s;
    free(u);
    free(v);
    free(a);
    free(b);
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
