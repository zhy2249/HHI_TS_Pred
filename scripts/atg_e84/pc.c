// Linux x86-64 only. Out-of-band PC sampling. Never used for timing.
#define _GNU_SOURCE
#include <signal.h>
#include <sys/time.h>
#include <ucontext.h>
#include <link.h>
#include <stdio.h>
#include <stdlib.h>
static unsigned long base,samples[200000];static volatile sig_atomic_t count;
static void tick(int s, siginfo_t*info, void* ptr){
 if(count<200000) samples[count++]=((ucontext_t*)ptr)->uc_mcontext.gregs[REG_RIP]-base;
}
static int maininfo(struct dl_phdr_info *p, size_t s, void*v){
 base=p->dlpi_addr;return 1;
}
__attribute__((constructor)) static void init(void) {
 if(!getenv("E82_PC"))return;
 dl_iterate_phdr(maininfo,0);
 struct sigaction a={0};a.sa_sigaction=tick;a.sa_flags=SA_SIGINFO|SA_RESTART;
 sigemptyset(&a.sa_mask);sigaction(SIGPROF,&a,0);
 struct itimerval it={{0,1000},{0,1000}};setitimer(ITIMER_PROF,&it,0);
}
__attribute__((destructor)) static void end(void){
 const char *fname=getenv("E82_PC"); if(!fname)return;
 struct itimerval it={0};setitimer(ITIMER_PROF,&it,0);
 FILE*f=fopen(fname,"ab");if(f){fwrite(samples,sizeof(long),count,f);fclose(f);}
}
