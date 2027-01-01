// Linux: a small parent avoids inheriting Python's resident set at fork.
#define _GNU_SOURCE
#include <stdio.h>
#include <unistd.h>
#include <time.h>
#include <sys/wait.h>
#include <sys/resource.h>
#include <stdlib.h>
static double now(void) {
    struct timespec t;
    if(clock_gettime(CLOCK_MONOTONIC_RAW, &t)) abort();
    return t.tv_sec + t.tv_nsec * 1e-9;
}
int main(int argc, char **argv) {
    if(argc < 2) return 1;
    struct rusage ru;
    int status;
    double start=now();
    pid_t p=fork();
    if(!p){execvp(argv[1],argv+1); _exit(127);}
    if(p<0 || wait4(p,&status,0,&ru)!=p || !WIFEXITED(status) || WEXITSTATUS(status)) return 1;
    double elapsed=now()-start;
    fprintf(stderr,"\nSTATS %.6f %ld %ld %ld\n",elapsed*1000,ru.ru_maxrss,ru.ru_nivcsw,ru.ru_majflt);
}
