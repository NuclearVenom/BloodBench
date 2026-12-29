#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#include <vector>

int64_t search(int64_t cols, int64_t left, int64_t right, int64_t allow) {
    if (cols == 2047) {
        return 1;
    }
    int64_t slots = ((2047 ^ ((cols | left) | right)) & allow);
    int64_t total = 0;
    while (slots > 0) {
        int64_t bit = (slots & (-slots));
        slots = (slots - bit);
        total = (total + search((cols | bit), (((left | bit) << 1) & 2047), ((right | bit) >> 1), 2047));
    }
    return total;
}

double kernel(int64_t seed) {
    return (double)(search(0, 0, 0, (2047 ^ (1 << (seed % 11)))));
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
