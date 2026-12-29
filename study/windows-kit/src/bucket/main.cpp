#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <vector>

struct State {
    int64_t x,y,z;
    int64_t step(int64_t qty) {
        this->x = (this->x + this->y);
        if (this->x > this->z) {
            this->x = this->z;
        }
        if (qty > this->x) {
            return 0;
        }
        this->x = (this->x - qty);
        return qty;
    }
};

double kernel(int64_t seed) {
    State first { 0, 13, 120 };
    State second { 0, 11, 79 };
    int64_t s = 0;
    for (int64_t i = 0; i < 800000; ++i) {
        int64_t v = first.step(((i * seed) % 41));
        s = ((s + second.step(v)) + second.x);
    }
    return (double)(s);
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
