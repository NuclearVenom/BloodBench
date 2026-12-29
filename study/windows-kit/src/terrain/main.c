#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    int64_t *pixels = calloc((256 * 168), sizeof(int64_t));
    double *zbuf = calloc((256 * 168), sizeof(double));
    for (int64_t j = 0; j < 480; ++j) {
        for (int64_t i = 0; i < 640; ++i) {
            double x = ((double)((i - 320)) * 0.014);
            double z = (2.0 + ((double)(j) * 0.012));
            double u = ((x + 1.1) + ((double)((seed % 5)) * 0.1));
            double v = (x - 1.3);
            double h = ((1.9 / ((1.0 + (u * u)) + ((z - 5.5) * (z - 5.5)))) + (1.4 / ((1.0 + (v * v)) + ((z - 4.2) * (z - 4.2)))));
            int64_t xx = (128 + (int64_t)(((160.0 * x) / z)));
            int64_t yy = (62 + (int64_t)(((160.0 * (1.3 - h)) / z)));
            if ((xx >= 0) && (xx < 256) && (yy >= 0) && (yy < 168)) {
                int64_t off = ((yy * 256) + xx);
                if ((zbuf[off] == 0.0) || (z < zbuf[off])) {
                    zbuf[off] = z;
                    pixels[off] = (int64_t)(((100.0 + (78.0 * h)) - (9.0 * z)));
                }
            }
        }
    }
    int64_t s = 0;
    for (int64_t p = 0; p < (256 * 168); ++p) {
        s = (s + (pixels[p] * ((p % 127) + 1)));
    }
    double result_value = (double)(s);
    free(pixels);
    free(zbuf);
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
