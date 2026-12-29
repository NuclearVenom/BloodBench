#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    int64_t n = 96;
    double *x = calloc(n, sizeof(double));
    double *y = calloc(n, sizeof(double));
    double *u = calloc(n, sizeof(double));
    double *v = calloc(n, sizeof(double));
    for (int64_t i = 0; i < n; ++i) {
        x[i] = ((double)(((((i * 173) + seed) % 199) - 99)) / 100.0);
        y[i] = ((double)(((((i * i) + (seed * i)) % 211) - 105)) / 100.0);
        u[i] = (0.1 * y[i]);
        v[i] = ((-0.1) * x[i]);
    }
    for (int64_t t = 0; t < 72; ++t) {
        for (int64_t i = 0; i < n; ++i) {
            double ax = 0.0;
            double ay = 0.0;
            for (int64_t j = 0; j < n; ++j) {
                double dx = (x[j] - x[i]);
                double dy = (y[j] - y[i]);
                double r = (((dx * dx) + (dy * dy)) + 0.001);
                double fac = (1e-05 / (r * sqrt(r)));
                ax = (ax + (fac * dx));
                ay = (ay + (fac * dy));
            }
            u[i] = (u[i] + ax);
            v[i] = (v[i] + ay);
        }
        for (int64_t k = 0; k < n; ++k) {
            x[k] = (x[k] + (0.001 * u[k]));
            y[k] = (y[k] + (0.001 * v[k]));
        }
    }
    double s = 0.0;
    for (int64_t i = 0; i < n; ++i) {
        s = (s + (((x[i] * x[i]) + (y[i] * y[i])) * (double)((i + 1))));
    }
    double result_value = s;
    free(x);
    free(y);
    free(u);
    free(v);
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
