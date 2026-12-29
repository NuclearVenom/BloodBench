#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>

typedef struct { int64_t x,y,z; } State;
int64_t step(State *self, int64_t qty) {
    self->x = (self->x + self->y);
    if (self->x > self->z) {
        self->x = self->z;
    }
    if (qty > self->x) {
        return 0;
    }
    self->x = (self->x - qty);
    return qty;
}

double kernel(int64_t seed) {
    State first = { 0, 13, 120 };
    State second = { 0, 11, 79 };
    int64_t s = 0;
    for (int64_t i = 0; i < 800000; ++i) {
        int64_t v = step(&first, ((i * seed) % 41));
        s = ((s + step(&second, v)) + second.x);
    }
    return (double)(s);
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
