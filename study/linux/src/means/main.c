#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>

double kernel(int64_t seed) {
    double *x = calloc(4096, sizeof(double));
    double *y = calloc(4096, sizeof(double));
    double *a = calloc(8, sizeof(double));
    double *b = calloc(8, sizeof(double));
    double *u = calloc(8, sizeof(double));
    double *v = calloc(8, sizeof(double));
    int64_t *count = calloc(8, sizeof(int64_t));
    int64_t state = seed;
    for (int64_t i = 0; i < 4096; ++i) {
        state = ((state * 48271) % 2147483647);
        x[i] = ((double)((state % 4096)) / 4096.0);
        state = ((state * 48271) % 2147483647);
        y[i] = ((double)((state % 4096)) / 4096.0);
    }
    for (int64_t j = 0; j < 8; ++j) {
        a[j] = x[j];
        b[j] = y[j];
    }
    double loss = 0.0;
    for (int64_t t = 0; t < 24; ++t) {
        loss = 0.0;
        for (int64_t j = 0; j < 8; ++j) {
            u[j] = 0.0;
            v[j] = 0.0;
            count[j] = 0;
        }
        for (int64_t i = 0; i < 4096; ++i) {
            double best = 9.0;
            int64_t which = 0;
            for (int64_t j = 0; j < 8; ++j) {
                double dx = (a[j] - x[i]);
                double dy = (b[j] - y[i]);
                double z = ((dx * dx) + (dy * dy));
                if (z < best) {
                    best = z;
                    which = j;
                }
            }
            loss = (loss + best);
            u[which] = (u[which] + x[i]);
            v[which] = (v[which] + y[i]);
            count[which] = (count[which] + 1);
        }
        for (int64_t j = 0; j < 8; ++j) {
            if (count[j] > 0) {
                a[j] = (u[j] / (double)(count[j]));
                b[j] = (v[j] / (double)(count[j]));
            }
        }
    }
    double result_value = ((loss + a[0]) + b[1]);
    free(x);
    free(y);
    free(a);
    free(b);
    free(u);
    free(v);
    free(count);
    return result_value;
}

static int64_t now_ns(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC,&t);
    return t.tv_sec*1000000000LL+t.tv_nsec;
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
