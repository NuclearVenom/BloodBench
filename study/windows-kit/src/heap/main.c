#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    int64_t n = 45000;
    int64_t *a = calloc(n, sizeof(int64_t));
    int64_t x = seed;
    for (int64_t i = 0; i < n; ++i) {
        x = ((48271 * x) % 2147483647);
        a[i] = (x % 1000003);
    }
    for (int64_t t = 0; t < (((n / 2) + n) - 1); ++t) {
        int64_t top = (((n / 2) - 1) - t);
        int64_t size = n;
        if (top < 0) {
            size = (n + top);
            top = 0;
            int64_t tmp = a[0];
            a[0] = a[size];
            a[size] = tmp;
        }
        while (((top * 2) + 1) < size) {
            int64_t c = ((top * 2) + 1);
            if (((c + 1) < size) && (a[(c + 1)] > a[c])) {
                c = (c + 1);
            }
            if (a[top] >= a[c]) {
                break;
            }
            int64_t v = a[top];
            a[top] = a[c];
            a[c] = v;
            top = c;
        }
    }
    int64_t s = 0;
    for (int64_t j = 0; j < n; ++j) {
        s = (s + (a[j] * (1 + (j % 31))));
    }
    double result_value = (double)(s);
    free(a);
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
