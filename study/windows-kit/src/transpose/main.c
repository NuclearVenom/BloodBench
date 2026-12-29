#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    int64_t n = 1024;
    double *a = calloc((n * n), sizeof(double));
    double *b = calloc((n * n), sizeof(double));
    for (int64_t i = 0; i < (n * n); ++i) {
        a[i] = (double)((((i * seed) + 3) % 257));
    }
    for (int64_t tr = 0; tr < 32; ++tr) {
        for (int64_t tc = 0; tc < 32; ++tc) {
            for (int64_t i = (tr * 32); i < ((tr * 32) + 32); ++i) {
                for (int64_t j = (tc * 32); j < ((tc * 32) + 32); ++j) {
                    b[((j * n) + i)] = a[((i * n) + j)];
                }
            }
        }
    }
    double total = 0.0;
    for (int64_t i = 0; i < (n * n); ++i) {
        total = (total + (b[i] * (double)(((i % 29) + 1))));
    }
    double result_value = total;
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
