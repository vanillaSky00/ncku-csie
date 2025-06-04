/* main.c */
#include <string.h>
#include <stdlib.h>
#include "time_lab.h"

/* forward decls */
int cmd_list(int,char**);  int cmd_set(int,char**);  int cmd_adj(int,char**);
int cmd_sleep(int,char**); int cmd_alarm(int,char**);int cmd_ptimer(int,char**);

struct { const char *cmd; int (*fn)(int,char**); const char *help; } table[] = {
    {"list",   cmd_list,  "show major clocks"},
    {"set",    cmd_set,   "set wall clock (root) ISO-8601"},
    {"adj",    cmd_adj,   "slew clock by delta"},
    {"sleep",  cmd_sleep, "run sleep1 / sleep2 demo"},
    {"alarm",  cmd_alarm, "one-shot 5-s SIGALRM"},
    {"ptimer", cmd_ptimer,"10-ms periodic POSIX timer"},
};

int main(int argc, char **argv)
{
    if (argc < 2){
        puts("usage: ./time-lab <command> [args]\nCommands:");
        for (size_t i=0;i<sizeof(table)/sizeof(table[0]);++i)
            printf("  %-6s  %s\n",table[i].cmd, table[i].help);
        return 0;
    }
    const char *cmd = argv[1];
    for (size_t i=0;i<sizeof(table)/sizeof(table[0]);++i)
        if (!strcmp(cmd,table[i].cmd))
            return table[i].fn(argc-2, &argv[2]);
    puts("unknown command"); return 1;
}



/**
 *
 * cd linux-time-lab
 * make                                           # builds ./time-lab
 *
 * ./time-lab list
    # CLOCK_REALTIME           1716309071.123456789
    # CLOCK_MONOTONIC          215.987654321
    # CLOCK_PROCESS_CPUTIME_ID 0.012345678
    # CLOCK_THREAD_CPUTIME_ID  0.012345678

./time-lab sleep
    # sleep1 wall-time = 1000.4 ms
    # sleep2 wall-time = 1000.1 ms    ← might be shorter when CPU is busy

./time-lab alarm
    # armed for 5 s …
    # 🚀 rocket!

./time-lab ptimer
    # running 2 s at 10 ms …
    # handler ran 200 times (expected ~200)

sudo ./time-lab adj  0.5     # speed wall clock up by 0.5 s (slew)
sudo ./time-lab set  2030-01-01T00:00:00

 */