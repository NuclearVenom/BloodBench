#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    int64_t n = 960;
    int64_t *row = calloc((n + 1), sizeof(int64_t));
    for (int64_t k = 0; k < (n + 1); ++k) {
        row[k] = k;
    }
    for (int64_t i = 1; i < (n + 1); ++i) {
        int64_t last = (i - 1);
        row[0] = i;
        int64_t x = (((i * i) + (seed * i)) % 23);
        for (int64_t j = 1; j < (n + 1); ++j) {
            int64_t old = row[j];
            int64_t cost = last;
            if (x != (((j * 73) + (j * j)) % 23)) {
                cost = (cost + 1);
            }
            if ((row[(j - 1)] + 1) < cost) {
                cost = (row[(j - 1)] + 1);
            }
            if ((old + 1) < cost) {
                cost = (old + 1);
            }
            row[j] = cost;
            last = old;
        }
    }
    double result_value = (double)(row[n]);
    free(row);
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
