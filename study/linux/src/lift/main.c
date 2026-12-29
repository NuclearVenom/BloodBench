#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>

typedef struct { int64_t x,y,z; } State;
int64_t step(State *self, int64_t request) {
    if (self->z > 0) {
        self->z = (self->z - 1);
    }
    else {
        if (self->x == self->y) {
            self->y = request;
            self->z = 3;
        }
        else {
            if (self->x < self->y) {
                self->x = (self->x + 1);
            }
            else {
                self->x = (self->x - 1);
            }
        }
    }
    return ((self->x * 7) + self->z);
}

double kernel(int64_t seed) {
    State a = { 0, 0, 0 };
    State b = { 32, 32, 0 };
    int64_t s = 0;
    for (int64_t i = 0; i < 700000; ++i) {
        s = ((s + step(&a, ((i * seed) % 37))) + step(&b, ((i + seed) % 37)));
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
