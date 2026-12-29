#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    int64_t n = 192;
    double *a = calloc((n * n), sizeof(double));
    double *b = calloc(n, sizeof(double));
    for (int64_t i = 0; i < n; ++i) {
        b[i] = (double)((i + seed));
        for (int64_t j = 0; j < n; ++j) {
            a[((i * n) + j)] = ((double)((((((i * 37) + (j * 23)) + seed) % 29) - 14)) / 32.0);
        }
        a[((i * n) + i)] = (a[((i * n) + i)] + 120.0);
    }
    for (int64_t k = 0; k < n; ++k) {
        for (int64_t i = (k + 1); i < n; ++i) {
            double q = (a[((i * n) + k)] / a[((k * n) + k)]);
            a[((i * n) + k)] = q;
            b[i] = (b[i] - (q * b[k]));
            for (int64_t j = (k + 1); j < n; ++j) {
                a[((i * n) + j)] = (a[((i * n) + j)] - (q * a[((k * n) + j)]));
            }
        }
    }
    double s = 0.0;
    for (int64_t t = 0; t < n; ++t) {
        int64_t i = ((n - t) - 1);
        for (int64_t j = (i + 1); j < n; ++j) {
            b[i] = (b[i] - (a[((i * n) + j)] * b[j]));
        }
        b[i] = (b[i] / a[((i * n) + i)]);
        s = (s + (b[i] * (double)((i + 1))));
    }
    double result_value = s;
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
