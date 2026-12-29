#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <process.h>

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
unsigned __stdcall execute(void *addr) {
    Job *j = addr;
    j->val = kernel(j->seed,j->k);
    return 0;
}
double run(int64_t seed) {
    HANDLE t[4]; Job jobs[4]; double total=0;
    for(int k=0;k<4;k++) {
        jobs[k]=(Job){seed,k,0};
        t[k]=(HANDLE)_beginthreadex(NULL,0,execute,&jobs[k],0,NULL);
        if(!t[k])abort();
    }
    for(int k=0;k<4;k++){if(WaitForSingleObject(t[k],INFINITE)!=WAIT_OBJECT_0)abort();CloseHandle(t[k]);total+=jobs[k].val;}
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
