#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#include <process.h>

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
