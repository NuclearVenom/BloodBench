#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <vector>
#include <thread>

double kernel(int64_t seed, int64_t shard) {
    int64_t state = (seed + (shard * 1009));
    int64_t total = 0;
    for (int64_t i = 0; i < 5000; ++i) {
        int64_t pos = 0;
        for (int64_t j = 0; j < 120; ++j) {
            state = ((state * 48271) % 2147483647);
            if ((state % 2) == 1) {
                pos = (pos + 1);
            }
            else {
                pos = (pos - 1);
            }
        }
        total = (total + (pos * pos));
    }
    return (double)(total);
}

double run(int64_t seed) {
    std::thread t[4]; double vals[4],total=0;
    for(int k=0;k<4;k++)t[k]=std::thread([&,k]{vals[k]=kernel(seed,k);});
    for(int k=0;k<4;k++){t[k].join();total+=vals[k];}
    return total;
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
        double answer=run(seed);
        int64_t elapsed=now_ns()-t;
        printf("%lld %.17g %lld\n",(long long)seed,answer,(long long)elapsed);
    }
    return 0;
}
