#define _GNU_SOURCE
#include <sys/resource.h>
#include <sys/wait.h>
#include <stdio.h>
#include <spawn.h>
#include <time.h>
#include <unistd.h>
extern char **environ;
long long ns(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec*1000000000LL+t.tv_nsec;}
long us(struct timeval t){return t.tv_sec*1000000+t.tv_usec;}
int main(int argc,char **argv){
    pid_t pid; struct rusage r; int status;
    long long t=ns();
    int rc=posix_spawnp(&pid,argv[1],NULL,NULL,argv+1,environ);
    if(rc || wait4(pid,&status,0,&r)<0) return 125;
    long long dt=ns()-t;
    fprintf(stderr,"METRICS %lld %ld %ld %ld %ld %ld %ld %ld\n",dt,us(r.ru_utime),us(r.ru_stime),r.ru_maxrss,r.ru_minflt,r.ru_majflt,r.ru_nvcsw,r.ru_nivcsw);
    return WIFEXITED(status)?WEXITSTATUS(status):126;
}
