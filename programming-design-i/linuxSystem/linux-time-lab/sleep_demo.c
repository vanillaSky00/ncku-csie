/* sleep_demo.c */
#include "time_lab.h"
#include <unistd.h>

static void sleep1(void)
{
    struct timespec ts = {1,0};
    clock_nanosleep(CLOCK_MONOTONIC, 0, &ts, NULL);
}

static void sleep2(void)
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    ts.tv_sec += 1;
    clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &ts, NULL);
}

int cmd_sleep(int argc, char **argv)
{
    (void)argc;(void)argv;
    struct timespec start, end;

    clock_gettime(CLOCK_REALTIME,&start);
    sleep1();
    clock_gettime(CLOCK_REALTIME,&end);
    printf("sleep1 wall-time = %.3f ms\n", diff_ms(end,start));

    clock_gettime(CLOCK_REALTIME,&start);
    sleep2();
    clock_gettime(CLOCK_REALTIME,&end);
    printf("sleep2 wall-time = %.3f ms\n", diff_ms(end,start));
    return 0;
}
