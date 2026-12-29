#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <vector>

double kernel(int64_t seed) {
    int64_t n = 150000;
    std::vector<int64_t> dist(n, 0);
    std::vector<int64_t> q(n, 0);
    q[0] = seed;
    dist[seed] = 1;
    int64_t head = 0;
    int64_t count = 1;
    int64_t total = 0;
    while (head < count) {
        int64_t u = q[head];
        head = (head + 1);
        total = (total + (dist[u] * (u + 1)));
        for (int64_t k = 0; k < 5; ++k) {
            int64_t v = ((((u * (1 + (k * 12))) + 1) + (k * 7919)) % n);
            if (dist[v] == 0) {
                dist[v] = (dist[u] + 1);
                q[count] = v;
                count = (count + 1);
            }
        }
    }
    return (double)(total);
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
