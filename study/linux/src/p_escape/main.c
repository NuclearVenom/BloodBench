#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <time.h>
#include <pthread.h>

double kernel(int64_t seed, int64_t shard) {
    int64_t s = 0;
    for (int64_t j = (shard * 50); j < ((shard * 50) + 50); ++j) {
        for (int64_t i = 0; i < 320; ++i) {
            double a = (((double)((i - 208)) / 102.0) + ((double)(seed) * 0.0001));
            double b = ((double)((j - 100)) / 102.0);
            double x = 0.0;
            double y = 0.0;
            int64_t k = 0;
            while ((k < 80) && (((x * x) + (y * y)) < 4.0)) {
                double u = (((x * x) - (y * y)) + a);
                y = (((2.0 * x) * y) + b);
                x = u;
                k = (k + 1);
            }
            s = (s + k);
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
