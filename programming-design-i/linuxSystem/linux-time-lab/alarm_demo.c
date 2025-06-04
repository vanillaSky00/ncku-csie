/* alarm_demo.c */
#include "time_lab.h"
#include <signal.h>
#include <sys/time.h>
#include <unistd.h>

static void fire_rocket(void){ write(STDOUT_FILENO,"🚀 rocket!\n",10); }

static void handler(int signo){ (void)signo; fire_rocket(); }

int cmd_alarm(int argc, char **argv)
{
    (void)argc;(void)argv;
    signal(SIGALRM, handler);

    struct itimerval iv = { .it_value = {5,0}, .it_interval = {0,0}};
    if (setitimer(ITIMER_REAL,&iv,NULL)!=0) DIE("setitimer");
    puts("armed for 5 s …");
    pause();           /* wake on SIGALRM */
    return 0;
}
