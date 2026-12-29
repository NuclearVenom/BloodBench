#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#include <pthread.h>

double kernel(int64_t seed, int64_t shard) {
    int64_t lo = ((9000000 + (shard * 8000)) + (seed * 997));
    int64_t s = 0;
    for (int64_t i = lo; i < (lo + 8000); ++i) {
        if ((i % 2) == 1) {
            int64_t d = 3;
            while (((d * d) <= i) && ((i % d) != 0)) {
                d = (d + 2);
            }
            if ((d * d) > i) {
                s = (s + i);
            }
        }
    }
    return (double)(s);
}

typedef struct { int64_t seed,k; double val; } Job;
void *execute(void *addr) {
    Job *j = addr;
    j->val = kernel(j->seed,j->k);
    return NULL;
}
double run(int64_t seed) {
    pthread_t t[4]; Job jobs[4]; double total=0;
    for(int k=0;k<4;k++) {
        jobs[k]=(Job){seed,k,0};
        if(pthread_create(&t[k],NULL,execute,&jobs[k]))abort();
    }
    for(int k=0;k<4;k++){pthread_join(t[k],NULL);total+=jobs[k].val;}
    return total;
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
        double answer=run(seed);
        int64_t elapsed=now_ns()-t;
        printf("%lld %.17g %lld\n",(long long)seed,answer,(long long)elapsed);
    }
    return 0;
}
