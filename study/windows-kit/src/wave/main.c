#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    int64_t n = 96;
    double *u = calloc((n * n), sizeof(double));
    double *old = calloc((n * n), sizeof(double));
    double *nxt = calloc((n * n), sizeof(double));
    u[(((45 * n) + seed) + 32)] = 1.0;
    u[((52 * n) + 52)] = 0.5;
    for (int64_t t = 0; t < 100; ++t) {
        for (int64_t i = 1; i < (n - 1); ++i) {
            for (int64_t j = 1; j < (n - 1); ++j) {
                int64_t p = ((i * n) + j);
                double lap = ((((u[(p - 1)] + u[(p + 1)]) + u[(p - n)]) + u[(p + n)]) - (4.0 * u[p]));
                nxt[p] = (((1.996 * u[p]) - (0.996 * old[p])) + (0.21 * lap));
            }
        }
        for (int64_t k = 0; k < (n * n); ++k) {
            old[k] = u[k];
            u[k] = nxt[k];
        }
    }
    double s = 0.0;
    for (int64_t i = 0; i < (n * n); ++i) {
        s = (s + ((u[i] * u[i]) * (double)((1 + (i % 37)))));
    }
    double result_value = s;
    free(u);
    free(old);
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
