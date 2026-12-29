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
    int64_t step(int64_t amount) {
        if ((this->x + amount) >= 0) {
            this->x = (this->x + amount);
            this->y = (this->y + 1);
            return amount;
        }
        this->z = (this->z + 1);
        return 0;
    }
};

double kernel(int64_t seed) {
    State a { 1000, 0, 0 };
    State b { 1000, 0, 0 };
    int64_t s = 0;
    for (int64_t i = 0; i < 450000; ++i) {
        int64_t paid = a.step((-((i * seed) % 97)));
        b.step((-paid));
        int64_t back = b.step((-((i + seed) % 89)));
        a.step((-back));
        s = ((s + a.x) + (3 * b.x));
    }
    return (double)(((((s + (a.z * 7)) + b.z) + a.y) + b.y));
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
