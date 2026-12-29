#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    int64_t *pixels = calloc((192 * 128), sizeof(int64_t));
    for (int64_t j = 0; j < 128; ++j) {
        for (int64_t i = 0; i < 192; ++i) {
            double dx = ((double)((i - 96)) / 128.0);
            double dy = ((double)((j - 64)) / 128.0);
            double depth = 1.0;
            int64_t color = (15 + (j / 6));
            for (int64_t k = 0; k < 36; ++k) {
                double a = ((depth * dx) - ((double)((seed - 9)) * 0.012));
                double b = (((depth * dy) * 0.8) + ((depth - 3.0) * 0.6));
                double c = (((depth * dy) * 0.6) - ((depth - 3.0) * 0.8));
                double q = (sqrt(((a * a) + (b * b))) - 0.86);
                double dist = (sqrt(((q * q) + (c * c))) - 0.27);
                if (dist < 0.001) {
                    color = (245 - (5 * k));
                    break;
                }
                depth = (depth + (dist * 0.75));
                if (depth > 5.0) {
                    break;
                }
            }
            pixels[((j * 192) + i)] = color;
        }
    }
    int64_t s = 0;
    for (int64_t p = 0; p < (192 * 128); ++p) {
        s = (s + (pixels[p] * ((p % 127) + 1)));
    }
    double result_value = (double)(s);
    free(pixels);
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
