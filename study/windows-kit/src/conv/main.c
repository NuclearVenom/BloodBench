#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    double *x = calloc((128 * 128), sizeof(double));
    double *w = calloc(72, sizeof(double));
    for (int64_t i = 0; i < (128 * 128); ++i) {
        x[i] = ((double)((((i * seed) + (i / 127)) % 251)) / 256.0);
    }
    for (int64_t k = 0; k < 72; ++k) {
        w[k] = ((double)(((((k * 31) + seed) % 17) - 8)) / 16.0);
    }
    double total = 0.0;
    for (int64_t c = 0; c < 8; ++c) {
        double channel = 0.0;
        for (int64_t i = 0; i < 126; ++i) {
            for (int64_t j = 0; j < 126; ++j) {
                double z = 0.01;
                for (int64_t u = 0; u < 3; ++u) {
                    for (int64_t v = 0; v < 3; ++v) {
                        z = (z + (x[((((i + u) * 128) + j) + v)] * w[(((c * 9) + (u * 3)) + v)]));
                    }
                }
                if (z > 0.0) {
                    channel = (channel + z);
                }
            }
        }
        total = (total + (channel * (double)((c + 1))));
    }
    double result_value = total;
    free(x);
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
