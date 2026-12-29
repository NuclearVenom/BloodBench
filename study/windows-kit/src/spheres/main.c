#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    int64_t *pixels = calloc((256 * 168), sizeof(int64_t));
    for (int64_t j = 0; j < 168; ++j) {
        for (int64_t i = 0; i < 256; ++i) {
            double x = ((double)((i - 128)) / 165.0);
            double y = ((double)((j - 84)) / 165.0);
            double mag = (((x * x) + (y * y)) + 1.0);
            double best = 1000.0;
            int64_t color = (25 + (j / 4));
            for (int64_t k = 0; k < 6; ++k) {
                double a = (((double)(((k % 3) - 1)) * 1.45) + ((double)((seed % 7)) * 0.018));
                double b = ((double)(((2 * (k / 3)) - 1)) * 0.67);
                double c = (3.9 + (0.13 * (double)(k)));
                double dot = (((a * x) + (b * y)) + c);
                double disc = ((dot * dot) - (mag * ((((a * a) + (b * b)) + (c * c)) - 0.41)));
                if (disc > 0.0) {
                    double t = ((dot - sqrt(disc)) / mag);
                    if (t < best) {
                        best = t;
                        double light = ((((a - (t * x)) * 0.45) + ((b - (t * y)) * 0.7)) + ((c - t) * 0.45));
                        if (light < 0.0) {
                            light = 0.0;
                        }
                        color = (58 + (int64_t)((300.0 * light)));
                    }
                }
            }
            pixels[((j * 256) + i)] = color;
        }
    }
    int64_t s = 0;
    for (int64_t p = 0; p < (256 * 168); ++p) {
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
