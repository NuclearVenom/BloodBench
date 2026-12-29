#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>

double kernel(int64_t seed) {
    int64_t n = 60000;
    int64_t *parent = calloc(n, sizeof(int64_t));
    int64_t *size = calloc(n, sizeof(int64_t));
    for (int64_t i = 0; i < n; ++i) {
        parent[i] = i;
        size[i] = 1;
    }
    int64_t x = seed;
    int64_t s = 0;
    for (int64_t t = 0; t < 200000; ++t) {
        x = ((x * 48271) % 2147483647);
        int64_t u = (x % n);
        x = ((x * 48271) % 2147483647);
        int64_t v = (x % n);
        while (u != parent[u]) {
            parent[u] = parent[parent[u]];
            u = parent[u];
        }
        while (v != parent[v]) {
            parent[v] = parent[parent[v]];
            v = parent[v];
        }
        if (u != v) {
            if (size[u] < size[v]) {
                int64_t tmp = u;
                u = v;
                v = tmp;
            }
            parent[v] = u;
            size[u] = (size[u] + size[v]);
        }
        s = (s + size[u]);
    }
    double result_value = (double)(s);
    free(parent);
    free(size);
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
